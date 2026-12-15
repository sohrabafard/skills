---
name: alaa-laravel-rabbitmq-ext-amqp
description: "Driver mechanics for iamfarhad/laravel-rabbitmq, the native ext-amqp RabbitMQ queue driver for Laravel: ext-amqp in the image, the rabbitmq connection keys and RABBITMQ_* variables, poll versus consume worker mode, rabbitmq:consume flags, exchange binding, publisher confirms and the mandatory flag, delayed jobs, quorum and dead-letter settings, failure ownership, settlement failures, the connection pool, Octane and Horizon hooks, and release hazards up to 1.5.0. Use it when a Laravel service requires this package and you install it, write or review its queue config, a worker command or a publish path, diagnose lost, duplicated or stuck jobs, or migrate to it. Not for vladimir-yuldashev/laravel-queue-rabbitmq: that is /alaa-laravel-job-rabbitmq. Messaging architecture, outbox and DLQ replay are /alaa-async-messaging; names and platform values are /alaa-services-contract; retry and idempotency doctrine is /alaa-reliability-sla."
---

# Purpose

Run Laravel queued jobs on RabbitMQ through `iamfarhad/laravel-rabbitmq`, the native `ext-amqp` driver, with
no silently lost job, no hidden duplicate and a clean worker stop.

This skill owns the mechanics of this one driver: what each setting, flag and method does, and which
release changed it. `references/ownership-boundary.md` names the owner of every other decision.

## Before you act

1. Read the locked version of `iamfarhad/laravel-rabbitmq` in `<repo>/composer.lock`. When the package is
   absent and `vladimir-yuldashev/laravel-queue-rabbitmq` is present, stop and switch to
   `/alaa-laravel-job-rabbitmq`: the two drivers share no config key semantics.
2. When the locked version is below `1.5.0`, read `references/versions-and-upgrade.md` before any other
   step, and report each hazard of that release that touches the task. No configuration repairs those
   hazards; the upgrade does.
3. Treat each fact in this skill as true for release `1.5.0` only. Before you rely on a default, a flag, a
   config key or a method, confirm it in the installed source under
   `<repo>/vendor/iamfarhad/laravel-rabbitmq/`. `references/source-map.md` separates what this skill
   verified in code from what it took from upstream documentation.

## Router

| You are about to… | Read |
| --- | --- |
| add the package, build or change an image or CI runtime that boots the application, or check a PHP, Laravel or RabbitMQ version | `references/install-and-support.md` |
| write or edit a `rabbitmq` connection block, `<repo>/config/rabbitmq.php`, a second RabbitMQ connection, TLS settings, or any `RABBITMQ_*` variable | `references/config-keys.md` |
| change how a job is published: exchange, routing key, binding, publisher confirms, transactions, a delayed job, `after_commit`, queue type, or a direct `publishToExchange` or RPC call | `references/publishing-and-topology.md` |
| write a worker command, choose poll or consume mode, set a timeout or prefetch, write a process-manager or Deployment worker entry, enable Horizon mode, or consume a message from a non-Laravel producer | `references/workers.md` |
| size or debug the connection pool, publish from an Octane worker, configure several broker hosts, or read `rabbitmq:pool-stats` | `references/pool-and-octane.md` |
| change failure routing or a dead-letter setting, or diagnose a job that is lost, duplicated, stuck, looping or recorded as failed twice, or a worker that crashes or restarts in a loop | `references/failures-and-diagnosis.md` |
| assert what a release contains, upgrade or roll back the package, or migrate from another queue driver | `references/versions-and-upgrade.md` |
| decide which source wins, quote an upstream statement, or the task names a version, a release, Laravel 13, a CVE or an upstream issue | `references/source-map.md` |
| state a rule, choose a value or a name, or edit code on ground this skill does not own | `references/ownership-boundary.md` |

# Hard constraints

Each constraint states a driver fact and its required action. Each number is an upstream default.

**1. `ext-amqp` is present in every PHP runtime that boots the application.** That includes the worker CLI,
PHP-FPM or Octane, and the CI image. The driver has no pure-PHP fallback transport, so a runtime without the
extension fails on the first queue call.

**2. Set the read timeout by process role.** A `consume`-mode worker needs `read_timeout` `0`, because a
non-zero value aborts the blocking `basic_consume` each time the queue is idle for that long. A `poll`-mode
worker or a publishing process needs at least twice the heartbeat, so that a half-open TCP connection cannot
hang it. One variable, `RABBITMQ_READ_TIMEOUT`, sets the value for a whole process, so a service that runs
both roles gives each role its own value.

**3. A non-empty `exchange` needs one matching binding and the mandatory flag.** The driver declares the
exchange and the queue and binds them with the configured routing key. A second, hand-made binding on a
different routing key delivers each job twice. Publisher confirms acknowledge an unroutable message after the
broker discards it; only `publisher_confirms.mandatory`, with confirms enabled, turns that loss into a
reported failure.

**4. Each queue has exactly one failure sink.** `failed.ownership` selects it. Never combine the `exchange`
value with a dead-letter exchange on the same source queue, because the same failure is then recorded twice
with two retention and replay policies.

**5. Queue arguments apply only at the first declare.** A later change to `quorum`, `lazy`, priority,
dead-letter or delivery-limit configuration does nothing to an existing queue; the driver logs the broker's
`406` refusal as a warning. Applying the change means deleting and redeclaring the queue in a drain window.
`rabbitmq:queue-delete` and `rabbitmq:queue-purge` destroy messages: run either one only with the user's
explicit authorization for that queue.

**6. Every handler and every `failed()` method is idempotent.** A failed acknowledgement throws
`SettlementException` and the broker redelivers the job after its work succeeded. A crash between the
`failed_jobs` write and the reject redelivers a job that is already recorded as failed.
`alaa-reliability-sla references/60-idempotency.md` owns the idempotency contract.

**7. A broker redelivery does not spend `--tries`.** The driver counts attempts from the `laravel.attempts`
message header, and only `release()` increments it. A message that returns after a crash or an unsettled
delivery carries the same count, so a job that kills its worker loops until a quorum-queue delivery limit
stops it. Before you rely on `--tries` as the only bound, read `references/failures-and-diagnosis.md`,
section *What bounds a job*.

**8. Prefetch stays at `1` until a measurement justifies more.** `basic.qos` governs `consume` mode only. A
single-threaded worker runs one job at a time, so each extra prefetched message waits unacknowledged behind
it and becomes a redelivery on a timeout or a crash. Before you raise it, read
`alaa-async-messaging references/30-consuming-ack-and-prefetch/40-prefetch.md`.

**9. Cast each numeric and boolean value in an application-owned config file.** Laravel's `env()` returns a
number as a string, and the driver assigns it to a typed property under `strict_types`. Write
`(int) env(...)` and `(bool) env(...)`, as the package's own config file does.

**10. Before you publish from an HTTP request path, read
`alaa-async-messaging references/20-publishing-and-the-outbox.md`.** It owns the rule for a request-path
publish, and it holds the connect, retry and confirm waits measured on this driver.

**11. Before you set `RABBITMQ_WORKER=horizon`, read
`alaa-async-messaging references/70-laravel-redis-and-horizon.md`.** The driver ships an optional Horizon
event integration. That reference owns whether a fleet service may rely on Horizon for RabbitMQ jobs.

# When NOT to use

- The service requires `vladimir-yuldashev/laravel-queue-rabbitmq`: use `/alaa-laravel-job-rabbitmq`.
- The queue runs on Redis, a database or SQS, and no move to this driver is planned.
- The transport decision, event topology, the outbox or DLQ replay: use `/alaa-async-messaging`.
- A queue, exchange or vhost name, or a timeout, retry or prefetch value: use `/alaa-services-contract`.
- The task is broker cluster administration, or a Go or non-Laravel AMQP client.

# Stop

- Finish when the change matches the installed release, each touched constraint above holds, and the report
  below is complete.
- When the installed source contradicts this skill, follow the source, name the contradiction in the report,
  and do not restate the skill's claim as fact.
- When a task needs a queue deleted, purged or redeclared, or a package upgrade that the user did not ask
  for, report the need and stop before that action.

# Output contract

Report:

- the locked driver version and the file or command that confirmed it;
- each config key or variable changed, and the behaviour it produces;
- the worker mode, the read timeout per process role, and the prefetch count;
- the failure sink of each touched queue;
- each topology change that an existing queue will refuse, and the redeclare it needs;
- the rollback step;
- each fact taken from this skill and not confirmed in installed source.
