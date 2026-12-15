# Telemetry and proof

Read this when instrumenting a publisher, a consumer or a relay, when writing the two required tests, and
when deciding what a reviewer must see before a message-plane change merges. Every metric name below is
registered in `alaa-services-contract references/24-metric-registry.md`; this file states which registered
observable proves which condition, and states no name of its own.

**Never invent a metric, log-field, event or error-code name.** Take it from `/alaa-services-contract` and request registration there when the one you need is missing. An invented
name diverges across services, and no dashboard or alert can read three spellings of one idea.

## Which observable proves which failure class

| Failure class in `50-failure-classes.md` | The observables that identify it |
|---|---|
| 1 broker unreachable | `alaa_queue_messages_published_total` flat; `alaa_dependency_request_failures_total` rising; `alaa_outbox_depth` rising |
| 2 consumer stuck | broker unacknowledged count high; `alaa_queue_backlog` rising; `alaa_queue_messages_consumed_total` flat; `alaa_worker_memory_bytes` rising |
| 3 poison loop | `alaa_queue_retries_total` rising with `alaa_queue_messages_consumed_total` flat |
| 4 duplicate storm | duplicate effects with the receipt duplicate counter flat; `alaa_queue_retries_total` elevated |
| 5 outbox stalled | `alaa_outbox_depth` and `alaa_outbox_oldest_age_seconds` rising; `alaa_outbox_published_total` flat |
| 6 DLQ filling | `alaa_queue_dead_letter_total` rising with the live queue draining |
| 7 replay duplicated | duplicate effects immediately after a replay, duplicate counter flat |
| 8 confirm timeout | `alaa_outbox_publish_failures_total` rising while `alaa_queue_messages_consumed_total` keeps pace |

**`alaa_outbox_oldest_age_seconds` is the single most load-bearing gauge on this plane**, because it is the
only one that separates a relay that is slow from a row that will never publish. Depth alone cannot: a
steady depth with a stuck oldest row looks healthy.

**`alaa_queue_consumer_lag_seconds` is the age of the oldest unconsumed message**, not an offset difference.
Read it as latency, and alert on it rather than on backlog depth, because depth is meaningless without the
consumption rate beside it.

## Cardinality

**Label a message-plane metric by queue name, message type, and outcome, and by nothing else.** Tenant,
project, user, message identifier, correlation identifier and error message are all unbounded in principle,
and one unbounded label multiplies every series on the metric until the metrics backend degrades for every
service sharing it.

**A tenant or a message identifier belongs in a log field or a trace attribute, where it costs one record
rather than one series.** That is also where an incident actually needs it: grouping a DLQ by tenant, as
`50-failure-classes.md` requires, is a log query, not a metric query.

## Correlation

**Propagate the trace context through the message.** A publish creates a span; the envelope carries the
trace context; the consumer continues that trace rather than starting a new one. Without it a message plane
is a hole in every trace, and the question "which request caused this consumer error" has no answer.

**Log the message identifier and the idempotency key on every consume, on both the success and the failure
path.** These are what make a duplicate investigation possible: without the key in the log, comparing two
duplicated effects cannot show whether the key derivation was the defect.

**Never log a message body containing personal data.** The body is available from the dead-letter queue when
one is genuinely needed, and a log pipeline retains it far longer than the message plane does.

Requirement levels, gates and alert authoring are `/alaa-observability-soc`.

## The two required tests

Both ship with every change to a consumer or a dead-letter route.

**The redelivery test.** Deliver one message twice to the real handler, against a real database with the
real uniqueness constraint in place. Assert three things: exactly one business effect exists; exactly one
receipt row exists; the duplicate counter incremented by exactly one. A test that asserts only "no error on
the second delivery" passes against a handler that silently performed the effect twice.

**The dead-letter test.** Record broker version, queue type, effective policy and the driver's actual
AMQP return method. Exhaust counted failures past the delivery limit; separately prove the application
bound for any non-counting returns identified in `40-dead-letter-and-replay.md`. Assert the message is present on
`<queue>.dlq` with routing key `<live-key>.failed`, that the live queue is empty, and that
`alaa_queue_dead_letter_total` incremented. A route no test has exercised is a configuration hope, and the
incident is where it gets discovered.

**When timeout or consumer recovery changes**, also exercise cancellation on the deployed capability
combination from `30-consuming-ack-and-prefetch.md`: an open channel with no subscription must fail
readiness or recover, and repeated timeouts must not silently bypass the retry bound.

**Both tests run against a real broker and a real database, not a fake.** An in-memory double cannot
reproduce a delivery limit, a dead-letter route, or a uniqueness constraint, which are the only three things
these tests exist to prove. Test-layer doctrine — what makes a test a test, and which layer proves what — is
`/alaa-testing-strategy`.

## What a reviewer must see before this merges

A message-plane change that does not present these has not been reviewed, whatever else was read:

1. The prefetch value and the measured handler p99 it was derived from.
2. The acknowledgement route taken for each of the three outcomes: success, transient failure, permanent
   failure.
3. The dead-letter target declared for every queue the change declares.
4. The registry row for every new broker name, merged before or with this change.
5. The two tests above, passing, on the deployed version.
6. The consumer-bounds checker at exit 0 in one run with one evidence file for each vhost, or exit 2 with all three manual
   results reported.

## Evidence for the consumer-bounds checker

The checker reads worker queues and the service identity from `<repo>/deploy/service.yaml` (ServiceContract v1).
It uses Python 3 and PyYAML. Supply one credential-free JSON file per vhost. The checker verifies configured
worker coverage across those files.
Collect owned queue and exchange names and intended dead-letter routes from the service's declaring source
or native topology export. Read observed arguments, effective policies, and bindings through the broker's
read-only inspection. Before accepting exit 0, reconcile the files against the service's declaring source and broker readback:
all owned work, retry and failure queues, every configured consumer site, and every live push subscription on
those queues. Include consumers outside the generated worker roles. The checker cannot discover evidence
omitted from both inputs. It does not execute service code, contact the broker or read environment files.

- `service`, `vhost`: exact service identity and inspected vhost.
- `consumers`: each distinct consumer has an `id`, a repo-relative `source` file, `queue`, and `mode`.
  For a deployment worker, set `workload` to its contract name if different from `id`. Set `mode: "poll"` only
  for a proven single-message polling path. For `mode: "push"`, record the resolved integer `prefetch_count`
  and whether source explicitly sets it (`prefetch_configured`). Record zero for an unbounded consumer.
  Omit unknown values so the checker reports them as unresolved.
- `subscriptions`: independently read the RabbitMQ consumer list for the vhost, filtered to the owned queues.
  Record each subscription's unique `id`, exact `queue`, effective integer `prefetch_count` and matched configured
  `consumer` ID. Leave the ID unset when attribution is unverified. Use an empty list only after confirming that
  the owned queues have no push subscriptions.
- `queues`: records have `name`, declaring `source`, observed `type`, `arguments` and RabbitMQ's
  `effective_policy_definition`. On each live work queue, set `expected_dead_letter` to the intended
  `queue`, `dead-letter-exchange` and `dead-letter-routing-key`. Use the empty string for the default exchange.
  When RabbitMQ retains the message's original routing key, omit `expected_dead_letter`. The checker reports
  unresolved. Verify the effective exchange and each original key's binding to the intended failure queue manually.
- `exchanges`: owned `name`, declaring `source`, and observed `type`. Include each named dead-letter exchange.
  `bindings`: observed `source` (exchange),
  `destination`, `destination_type` and `routing_key`. Use an empty list when none apply.

C1 checks each consumer. C2 checks effective routing with queue arguments, the configured target and an observed
binding on an observed direct exchange for named destinations. C3 checks the configured operands and applies legacy exceptions only to the exact
owner and observed work/failure pair in the registry. Readiness, retry limits, and full topology conformance
still need their own proof. With no evidence file, configured names can still produce findings, while effective
checks remain unresolved. Run `python3 "$SKILL_DIR/scripts/test_consumer_bounds.py"` to test the checker itself.
