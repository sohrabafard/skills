# Publishing and the outbox

Read this before writing a publish call, before adding or tuning an outbox relay, and whenever deciding
whether a fact has to survive the broker being unreachable. It owns the publish path, the outbox row's state
set and transitions, relay tuning, and the outbox's operational surface.

## The ordering rule

**Publish after the transaction that made the fact true commits.** A message published inside the
transaction is visible to a consumer that then reads a row the transaction has not committed, and when the
transaction rolls back the message describes something that never happened. This defect does not reproduce
under low load and does not appear in a single-file review; it appears in production as a consumer reading a
row that does not exist.

Two mechanisms satisfy the rule and there is no third:

- **The outbox.** The message is written to a durable row inside the business transaction, and a separate
  relay publishes it. Use it whenever the fact must reach a consumer at least once.
- **Commit-aware dispatch.** The framework defers the publish until after commit. Use it only when losing
  the message is acceptable, because the process can die between the commit and the publish and nothing
  records that the message was owed.

**Choosing between them is a recorded decision, not a default.** A change that introduces a durable fact
either introduces the outbox or documents the route as best-effort. Choosing silently produces the second
while everyone downstream believes the first.

## Publisher confirms

**Without a publisher confirm, broker acceptance is unknown; code must not report confirmed publish
success.** The broker may have persisted the message and lost the confirm, or lost the message before
persisting it. A socket write proves neither outcome. `50-failure-classes.md`, class 8, owns diagnosis.

Two consequences:

- **A request-path publish does not wait on a confirm.** Waiting couples user-facing latency to broker
  latency, which is the coupling the outbox exists to remove. Durability comes from the outbox row.
- **A relay waits for the broker confirm before finalizing a row as published.** Keep an unconfirmed
  publish eligible for retry under the relay's existing retry and terminal disposition rules. Keep the
  message identity and idempotency key on retry so consumer deduplication handles an already accepted copy.

**Unverified this session:** `mqkit`'s publisher-confirm surface, its publish timeout behaviour, and its
behaviour on a broker nack were not readable from the mounted repository. Verify each against `mqkit` source
before writing code that depends on one, and record what you found. Do not assume the confirming publisher
exposes a timeout.

The publish timeout and the retry budget are values, and values are
`alaa-services-contract references/22-failure-load-and-deprecation-contract.md`.

## The outbox row: state set and transitions

The normal publish path has these states. Use the relay's verified state model for maintenance outcomes.

| State | Meaning | Leaves it when |
|---|---|---|
| `pending` | written inside the business transaction, not yet claimed | a relay claims it |
| `claimed` | one relay pass holds it, with the claim's own expiry | the publish is confirmed, or the claim expires |
| `published` | the broker confirmed it | the row is deleted or archived |

Rules that hold on the transitions:

- **A row is claimed with `FOR UPDATE SKIP LOCKED`, never with a read-then-update.** Two relays running the
  same read-then-update both claim the same row and publish it twice.
- **A claim carries an expiry, and an expired claim returns the row to `pending`.** Without an expiry, a
  relay that dies between claim and confirm strands the row forever and the fact is never delivered.
- **A row is never deleted to clear a backlog.** Consumers tolerate at-least-once delivery, so republishing
  is safe and a deleted row is a lost fact that nothing will detect.
- The claim query itself, its index, and the transaction-pooling constraints on it are
  `alaa-data-layer references/30-concurrency-projections-and-pooling.md` — `/alaa-data-layer`.

The browser-side outbox is `/alaa-indexeddb-browser-storage`,
`references/71-browser-outbox.md`. Its state set is deliberately different from this file's
`pending | claimed | published`: a browser claim mutates a status field in place and is released
only by a reaper, because the claiming context can cease to exist. `idempotencyKey` and at-least-once
delivery are shared vocabulary; `sending`, the reaper, `conflict` and `abandoned` are browser-only.

## Relay progress and regression tests

Count maintenance that advances the work, such as expiry closure, quarantine, or terminal dead-lettering,
only after the state change commits under the relay's fencing rules. Do not count a claim, rolled-back or
lost write, release, or deferral alone as progress. Exclude maintenance from broker recovery signals.

Use existing pass outcomes or saturation signals to judge whether ready work may remain. Add no probe
query when those signals suffice. Preserve scheduled run budgets, single-flight and overlap protections,
fencing, cancellation, failure backoff, and readiness. Honor deliberate bounded one-shots, including
when more work is ready.

When changing drain behavior across passes, require a regression through the relay's scheduling path.
Fill a batch with maintenance-only work and place eligible work behind it. Assert that the batch commits
with zero broker confirms and the relay processes the remaining work before waiting. Configure a larger
poll interval. For a bounded run, leave enough time before the deadline for the full interval. Assert
that an empty pass waits for that interval. Cover the applicable failure and budget stops even when
work may remain.

Evaluate the two rules below independently against the relay's existing run limit and watchdog.
Keep the command's existing flags, timeouts, and supervision model.

## Bounded relay runs

Apply this rule to a relay command running with an existing positive time limit. Identify the unit of
work from the command's contract. Use the command's existing clock to set the deadline once when the
run loop begins.
Before starting each unit, exit if the deadline has arrived. Include immediate continuation after
progress in this check. Let the active unit finish under its existing limits on starting a
publish, waiting for broker confirms, and settling outcomes.

Before each between-unit sleep, recompute the time remaining. Exit without calling the sleeper when
the remaining time is zero or less. Otherwise, sleep for the smaller of the requested wait and the
time remaining. For an idle pass, the requested wait is the configured poll interval. Check the
deadline again after waking, before starting another unit.

Prove this through the command's scheduling path with a controllable clock and a recording sleeper.
For example, with a 1 s limit and a 5 s poll interval, assert these outcomes:

| First pass | Expected outcome |
|---|---|
| Idle at 20 ms | Request a 980 ms sleep. Waking at 1000 ms or later starts no second pass. |
| Finishes at 1300 ms | The pass completes, including any publish and settlement already in progress. No sleep or second pass. |
| Reports progress at 1000 ms | Exit without sleeping or starting another pass. |

## Supervised relay startup

Apply this guard only in supervised mode when the relay has a heartbeat watchdog. Read the effective
poll interval and heartbeat budget through the configuration used by that workload. Compare both in
milliseconds. If the poll interval is greater than or equal to the heartbeat budget, exit nonzero
and name both settings in full in the error. Run the guard before the first scan,
claim, publish, or heartbeat write, including during maintenance. Compare the two configured durations
directly, without including pass duration, an estimate, or a safety margin. Ordinary and one-shot runs
bypass this guard and need no heartbeat configuration for it.

Test the command's startup path with the workload's configuration overrides. In an Auth fixture with
`DAEMON_HEARTBEAT_BUDGET_SECONDS=125`, `SMS_RELAY_POLL_INTERVAL_MS=124999` passes the guard and
`125000` and `125001` fail. Change the budget to 126 s and verify that 125000 ms now passes. For
rejected configurations, including a supervised maintenance startup, assert a nonzero exit, both
setting names in the error, and zero scans, claims, publishes, and heartbeat writes. Verify that
ordinary and one-shot runs bypass the guard with heartbeat configuration absent.

## Relay tuning

Verify the batch and idle interval settings against the active relay source before tuning them.

**Size a batch to fit its scheduled run budget.** Use the measured p99 publish duration and the relay's
publish concurrency to estimate pass duration. State the batch size and the estimated pass duration in
the change. Prevent overlapping passes when a scheduled trigger arrives during a drain.

**Raise the batch before shortening the tick when the backlog grows.** A shorter tick spends a database
round trip per pass on an empty table for the whole time the system is idle, which is most of the time.

### Verify the active kit version

Check the active `outboxkit` source for publish timeout, attempt limits, backoff, and quarantine before
relying on them. An older version lacked all four and retried a failing row on every tick.

- Configure only keys the active kit reads.
- Validate the message body at write time when the relay has no terminal disposition for a permanently
  failing row, because the relay will keep retrying it.
- Watch `alaa_outbox_oldest_age_seconds` for a stuck row even when depth is flat.
  `60-telemetry-and-proof.md` holds the full set.

If the active kit lacks a required capability, file the kit change request at
`alaa-go-chi-development assets/templates/kit-change-request.md`, through `/alaa-go-chi-development` — never a local reimplementation of the relay.

## The outbox operational surface

This is what an operator or an agent may do to a live outbox, and what it must never do.

| Situation | Do this | Never do this |
|---|---|---|
| Depth climbing, publish counter climbing | The relay is publishing. Before raising the batch, check that pass duration fits the applicable run budget and preserves overlap protections | Delete rows to make the graph flat |
| Depth climbing, publish counter flat | Check the broker connection first, then the relay process. The relay is not publishing | Restart the relay repeatedly without reading why it stopped |
| One row `claimed` past the claim expiry, no live relay holding it | Return it to `pending` and let the normal relay take it | Publish it by hand; a hand publish bypasses the confirm and the counter |
| Oldest-row age climbing while depth is flat | One row is failing permanently. Read its body, fix the cause, and let the relay drain it | Delete the row before capturing its body — the body is the only evidence of the defect |
| Broker down, outbox filling | Nothing. This is the design working; the request path is unaffected | Fail requests, or bypass the outbox with a direct publish |
| Draining a backlog after an outage | Let the relay drain at its configured rate, and watch consumer error rate as it does | Raise the batch mid-incident so a backlog becomes a thundering herd on the consumer |

**Readiness: the outbox table is a required dependency and the broker is not.** A service reports itself not
ready when it cannot reach the outbox table, because it can no longer accept the writes that produce facts.
A service does not report itself not ready when the broker is unreachable, because the outbox is precisely
what lets it keep serving through a broker outage, and failing readiness on the broker converts a broker
outage into a service outage. This is deployed today: the `tusd` service's readiness check includes the
outbox table and deliberately excludes RabbitMQ.

## The seam every external-send skill consumes

**An external send — a provider message, an upload completion, a notification — is dispatched from a durable
row, never from inside the request that created it.** The request commits the row; a worker or relay
performs the send. A send issued inside the request makes the provider's availability the route's
availability, and a provider timeout then leaves nobody able to say whether the send happened.

**An HTTP request never publishes to RabbitMQ for best-effort work, such as a cache repair.** Do the work in the request
with its own bounded wait, or accept its loss and log it. Reason: the wait of one publish cannot be bounded below the
request budget by any connect, write or confirm setting. Evidence, measured in `comment-service` (Beads `alaa-4erg4`,
2026-12-15): ext-amqp 2.1.2 has a fixed AMQP handshake of about 12.01 s; the `iamfarhad/laravel-rabbitmq` connection
factory retries 3 times with backoff; its `publisher_confirms.timeout` is cast to an integer. One in-request handover
took about 39 s with a silent broker, and about 81 s in the original bug, against a 70 s request budget. For a cache flush,
`/alaa-data-layer` `references/40-redis-verification-and-anti-patterns.md`, section *Freshness rule*, states what to do.

**The row's public id is the idempotency key presented to the provider**, unchanged across every retry of
that send. A key derived from request content — recipient plus template plus body — collides between two
legitimate sends and suppresses the second one, which on an OTP path means a user who asked twice receives
one code. Key doctrine is `alaa-reliability-sla references/60-idempotency.md` — `/alaa-reliability-sla`.

**Where a provider offers no idempotency mechanism, the row's state is the guarantee**: only a row in the
state that means "not yet sent" may dispatch, and the transition to "sent" commits before the next attempt
is possible. Without that, a redelivery re-sends and the provider has no way to refuse.
