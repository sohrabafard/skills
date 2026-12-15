# Failures and diagnosis

Read this when you change failure routing or a dead-letter setting, or diagnose a job that is lost,
duplicated, stuck, looping or recorded as failed twice, or a worker that crashes or restarts in a loop. All
facts are for release `1.5.0`. `references/config-keys.md` lists each key, variable and default.

Retry counts, backoff and the DLQ replay procedure are not decided here:
`alaa-reliability-sla references/20-retries.md` owns the retry doctrine, and
`alaa-async-messaging references/40-dead-letter-and-replay.md` owns dead-letter topology and replay.

## Where a permanently failed job goes

`failed.ownership` selects exactly one sink.

| Value | Behaviour |
| --- | --- |
| `broker` (default) | The driver rejects the job without requeue. The queue's `x-dead-letter-exchange` owns the failure. Without a dead-letter exchange on the queue, the broker drops the message; the `failed_jobs` row remains |
| `exchange` | The driver publishes a copy to the queue named by `failed.exchange`, through the default exchange, and then rejects the job without requeue |

- `exchange` on a queue that also has a dead-letter exchange records each failure twice.
- The driver reads the setting from the failing job's own connection and falls back to the connection named
  `rabbitmq`.
- Before `1.4.0` the driver always did both.

## Giving a queue a dead-letter route

Two mechanisms exist. Use one for each queue.

1. `reroute_failed` with `failed_exchange` and `failed_routing_key` attaches `x-dead-letter-exchange` to each
   queue the driver declares. `%s` in the routing key is the queue name. Upstream instructs you to declare
   and monitor the failed exchange and its queues as part of the deployment; this skill did not verify
   whether the driver declares them.
2. `Queue::connection('<name>')->setupDeadLetterExchange('<queue>')` creates the dead-letter exchange, the
   dead-letter queue and their binding for one queue, from the `dead_letter.*` keys. The dead-letter queue is
   named `<queue>` plus `dead_letter.queue_suffix`. `dead_letter.ttl` sets retention on it.

Both set a queue argument. Run either one before the target queue first exists; `SKILL.md` constraint 5
states why.

## What bounds a job

- `attempts()` returns the `laravel.attempts` message header plus one, and falls back to the same field in
  the payload. Verified in `<repo>/vendor/iamfarhad/laravel-rabbitmq/src/Jobs/RabbitMQJob.php` at `1.5.0`.
- `release()` republishes the job with the count incremented, so `--tries` and `$tries` bound a job that
  fails by throwing.
- A broker redelivery returns the identical message, so its count is unchanged. That covers a worker killed
  mid-job, a dropped connection, and a failed acknowledgement. `--tries` does not bound those returns.
- On a quorum queue, `delivery_limit` bounds them: the broker counts deliveries itself. RabbitMQ 4.x applies
  a default limit of `20` when none is set.
- A classic queue has no delivery limit. A job that kills its worker loops there until the handler or an
  application-level guard stops it.

## A failed acknowledgement

An `ack` or `reject` can fail: a broker restart, a dropped connection or an expired delivery tag.

- The driver drops the delivering channel and throws
  `iamfarhad\LaravelRabbitMQ\Exceptions\SettlementException`. Dropping the channel lets the broker redeliver.
  The original AMQP exception is available from `getPrevious()`.
- The driver never sends the delivery tag on a replacement channel, because a tag belongs to the channel
  that delivered the message.
- Laravel's worker reports the exception through the exception handler. With `--tries=1` it also records a
  failed job although the handler succeeded.
- Report `SettlementException` as its own signal, apart from ordinary job failures.
  `/alaa-observability-soc` decides the alert.

## The order of a terminal failure

1. Laravel marks the job failed and dispatches `JobFailed`.
2. The `JobFailed` listener of the failed-job provider writes the `failed_jobs` row.
3. The driver's own `JobFailed` listener, appended when the failure begins, then settles the delivery: the
   `exchange` copy first, the reject after it.

- When the failed-job provider throws, for example on a database outage or a missing table, step 3 does not
  run. The delivery stays unsettled and the broker redelivers it.
- A settlement failure in step 3 is reported through the exception handler and not thrown.
- The two writes are not atomic. A crash between step 2 and step 3 gives a redelivery and can give a second
  `failed_jobs` row.
- Releases before `1.4.2` rejected first and could lose the `failed_jobs` row.

## A topology mismatch

When configuration asks for a queue or exchange whose arguments differ from the existing one, the broker
answers `406 PRECONDITION_FAILED`. The driver logs a warning, retires the channel and keeps running on the
existing topology. Such a warning after a deploy means that the running topology does not match the
configuration. Releases before `1.4.2` hid the refusal.

## Symptoms

Check the locked version first. `references/versions-and-upgrade.md` lists what each release fixed.

| Symptom | Cause | Action |
| --- | --- | --- |
| A publish succeeds and no job arrives | A configured exchange with no matching binding, or a release before `1.4.2` that never bound the queue | Compare the bindings on the broker with the configured routing key; enable the mandatory flag |
| Each job runs twice | Two bindings on different routing keys | Remove the binding that the driver does not create |
| Each failure is recorded twice | `failed.ownership=exchange` on a queue with a dead-letter exchange | Select one sink |
| A delayed job never arrives | A release before `1.4.3`: the delay queue was deleted and not redeclared | Upgrade |
| A job retries without end | A release before `1.3.1`, or a broker redelivery with no delivery limit | Upgrade; read *What bounds a job* |
| A worker exits `1` on each stop, or restarts in a loop, on Laravel 13 | A release before `1.4.2` | Upgrade |
| `--max-jobs` or `--stop-when-empty` never fires on Laravel 13 | A release before `1.4.2` | Upgrade |
| A worker does not start on Laravel 13 and names an undefined option | A release before `1.4.0` | Upgrade |
| `TypeError`: cannot assign string to a property of type int | A numeric variable with no cast: a release before `1.4.2`, or an application-owned config file | Upgrade; add the cast |
| `Unhandled basic.ack method from server received` | Publisher confirms on a release before `1.4.0` | Upgrade |
| `Could not create queue. No channel available.` | A dead pooled channel on a release before `1.4.0` | Upgrade |
| `Connection pool exhausted` | A leak in an old release, or a real limit | `references/pool-and-octane.md` |
| `Broken pipe` after an idle period | Heartbeat `0` | Set a heartbeat |
| A `consume` worker aborts when its queue is idle | A non-zero read timeout | Set `read_timeout` to `0` for that process |
| A `consume` worker hangs with `--stop-when-empty` | A release before `1.4.2` | Upgrade |
| Messages stay unacknowledged while the application is in maintenance mode | A `consume` worker on a release before `1.4.2` | Upgrade |
| A change to quorum, lazy, priority or dead-letter settings has no effect | The queue already exists | Read *A topology mismatch* |
| `SettlementException` in the log | A failed acknowledgement | Read *A failed acknowledgement* |
| A failed job is recorded with `--tries=1` although the handler succeeded | A failed acknowledgement | The same |
| `BindingResolutionException` from the `RabbitMQ` facade, or a `TypeError` in the RPC client | A release before `1.4.2` | Upgrade |
| Horizon runs a delayed job twice | A release before `1.4.2` | Upgrade |
| `rabbitmq:pool-stats` shows an empty pool | The command reports its own process | `references/pool-and-octane.md` |
| `Class AMQPConnection not found` | `ext-amqp` is not loaded | `references/install-and-support.md` |
| A request takes tens of seconds while the broker is silent | Connect retries and the confirm wait | `SKILL.md` constraint 10 |
