---
name: alaa-async-messaging
description: "RabbitMQ message-plane architecture for the Ala fleet: the seam between a database commit and a published message, the transactional outbox and its operational surface, publisher confirms, the acknowledgement point, prefetch and consumer concurrency, dead-letter topology, and the DLQ replay procedure. Use it when adding or reviewing a publisher, a consumer, an outbox relay, a queue or exchange declaration, a dead-letter route, a redelivery or replay decision, or a live message-plane incident, and when deciding whether a fact must survive the broker being unreachable. Do not use it for Laravel driver mechanics such as config/queue.php keys or worker commands: /alaa-laravel-job-rabbitmq or /alaa-laravel-rabbitmq-ext-amqp; for retry, backoff, deadline or idempotency doctrine, which is /alaa-reliability-sla; for queue, exchange, metric and event names or any platform value, which are /alaa-services-contract; or for a service that has no broker lane."
---

# Alaa Async Messaging

RabbitMQ is the only broker this fleet runs. This skill owns the seam between a database transaction and a
message on it: how a fact leaves a committed transaction, when a consumer acknowledges, how many deliveries it holds unacknowledged, where a failed message goes, and how it is replayed.

One property holds through every failure below, and all three clauses hold at once: no committed fact is lost; no user-facing request waits on broker recovery; no redelivery produces a second business effect.

## Gate — does this service have a broker lane

Read the service's configured lanes first. No configured broker connection means no message plane. Say so
and stop. Do not add a broker for a rule to apply to. `alaa-go-chi docs/CONSUMERS.md:23` runs `wa-api` with
no `mqkit` and no `outboxkit`. `tusd` is the mirror: a broker-free upload plane that still runs an outbox
dispatched to RabbitMQ from a separate command.

## Hard constraints

1. **Every handler is safe to run twice, and the guarantee is a uniqueness constraint in the same store as
   the effect.** Delivery is at-least-once, and a check in code has a window that concurrency hits.
2. **Every consumer sets an explicit prefetch and concurrency bound at its construction site.** A library
   default holds unbounded unacknowledged deliveries, stranding the queue's working set in one process.
3. **A consumer commits its receipt row and business effect first, and acknowledges second.** A crash between
   ack and commit loses the message. In the reverse order, a crash only redelivers, which rule 1 makes safe.
4. **Every live queue declares a dead-letter target and a verified retry bound in the same change.**
   Quorum delivery limits bound counted failures; other return paths need an explicit application bound.
   Broker-version rules and the DLQ exception are `references/40-dead-letter-and-replay.md`.
5. **Publish a message only after the transaction that made its fact true commits. A fact that must
   survive an unreachable broker goes to a durable outbox row inside that transaction.** Publishing inside it
   exposes a row that may roll back. Publishing after commit without the row loses the fact on a crash.
6. **Every exchange, queue and routing-key name comes from `alaa-services-contract
   references/23-queue-and-exchange-registry.md`, registered before the declaring code merges.** Nobody drains an unregistered queue. It grows until the broker refuses publishes for the vhost.
7. **A message body is untrusted input. Validate it against a schema. Take tenant, actor and scope from
   it only when no trusted source carries them.** The broker authenticates the connection, never the payload.
8. **In a relay that drains across passes, distinguish committed maintenance progress, broker confirms,
   and an empty pass.** When a bounded pass succeeds with committed progress and ready work may remain,
   run another bounded pass immediately or enqueue one bounded asynchronous continuation. Honor the
   configured idle wait when a successful pass gives no basis to continue. Apply the stop conditions
   and regressions in `references/20-publishing-and-the-outbox.md`.

## References — read the row you match

| You are about to … | Read |
|---|---|
| choose event versus command, or name a broker object | `references/10-transport-and-topology.md` |
| publish, or design, tune, or review an outbox relay | `references/20-publishing-and-the-outbox.md` |
| bound waits or start another unit in a relay with a run deadline | [Bounded relay runs](references/20-publishing-and-the-outbox.md#bounded-relay-runs) |
| validate startup settings for a supervised relay with a heartbeat watchdog | [Supervised relay startup](references/20-publishing-and-the-outbox.md#supervised-relay-startup) |
| write a consumer, set prefetch, or place its ack | `references/30-consuming-ack-and-prefetch.md` |
| route a dead letter, or replay a DLQ | `references/40-dead-letter-and-replay.md` |
| diagnose a stall, backlog, duplicate, stuck row, or filling DLQ | `references/50-failure-classes.md` |
| instrument a publisher, consumer or relay | `references/60-telemetry-and-proof.md` |
| work a Laravel queue plane, or weigh Horizon against RabbitMQ | `references/70-laravel-redis-and-horizon.md` |
| repeat a version-sensitive claim about RabbitMQ or the kit | `references/90-source-map.md` |

`references/queues-best-practices.md` is a content-free redirect, not a ninth reference.

## When not to use this skill, and what owns each thing instead

- Retry, backoff, deadline, breaker, degradation and request-side idempotency, as doctrine carrying no Ala
  value: `/alaa-reliability-sla`.
- Every broker, metric, event and error-code **name**, and every platform **value**:
  `/alaa-services-contract`.
- Laravel driver mechanics — `config/queue.php`, worker commands, `queue:work` versus `rabbitmq:consume`:
  the skill of the installed driver package, `/alaa-laravel-job-rabbitmq` or
  `/alaa-laravel-rabbitmq-ext-amqp`; on conflict, mechanics there, architecture here.
- Event emission layer and timing: `/alaa-laravel-architecture`. Outbox claim
  query: `/alaa-data-layer`. Telemetry levels: `/alaa-observability-soc`. Fail-closed controls: `/alaa-security-review`.
  Quality bar: `/alaa-project-constitution`. Model and effort:
  `/alaa-prompting-guide`.
- A kit capability that does not exist: file
  `alaa-go-chi-development assets/templates/kit-change-request.md` and stop —
  `/alaa-go-chi-development`.

## Required tests

Both ship with every change to a consumer or dead-letter route; assertions in `references/60-telemetry-and-proof.md`.

- **A redelivery test** delivers one message twice to the real handler and asserts one business effect and
  one receipt row. Inspection does not establish idempotency.
- **A dead-letter test** exhausts the actual versioned retry path and asserts the message lands on
  `<queue>.dlq` with key `<live-key>.failed`. Non-counting returns need their own bounded-path proof.

## Gate script

Run from the service root with `SKILL_DIR` set to this skill's directory.

```sh
sh "$SKILL_DIR/scripts/check-consumer-bounds.sh" --root . --evidence /path/to/broker-evidence.json
```

- Exit **0**: the supplied evidence passed C1–C3.
- Exit **1**: findings; resolve each before declaring conformance.
- Exit **2**: incomplete inputs or evidence. Record the raw exit and check manually: each consumer's
  prefetch or bounded poll, each work queue's effective dead-letter route, and each name against the registry.
  Report each check. Naming exceptions apply only to C3. Exit 2 is never a pass.

When preparing the evidence or interpreting an unresolved check, read `references/60-telemetry-and-proof.md`.
Repeat `--evidence` once for each vhost in scope.

## What you report

Report each item, or that it does not apply and why: the prefetch set and the measured handler p99 behind it; the acknowledgement route per outcome (ack, requeue, reject-without-requeue); the dead-letter target for every queue touched; for a replay, the precondition proving the cause was gone and the count replayed; every absent kit capability and what replaced it.
