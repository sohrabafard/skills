# Versions and upgrade

Read this when you assert what a release contains, upgrade or roll back the package, or migrate from another
queue driver. Read 2026-12-15 from the upstream CHANGELOG, `UPGRADE.md`, `MIGRATION.md` and the release tags.

## Which release changed what

The CHANGELOG is the authority for the release of each change. `UPGRADE.md` files most `1.4.2` changes under
"Upgrading to 1.5.0"; the tags contradict it. Checked at the tags on 2026-12-15: `config/rabbitmq.php` has
heartbeat `0` and prefetch `10` at `1.4.1`, and heartbeat `60` and prefetch `1` at `1.4.2`; the
`--num-processes` default is `2` up to `1.4.5` and `1` at `1.5.0`.

Tags `1.4.4` and `1.4.5` exist and have no CHANGELOG section. This skill did not read them; treat a locked
`1.4.4` or `1.4.5` as `1.4.3` plus unknown fixes, and read the diff before you assert more.

| Release | Date | What it fixed or changed |
| --- | --- | --- |
| `1.3.1` | 2026-07-15 | `attempts()` always returned `1`, so a job with more than one try retried without end |
| `1.4.0` | 2026-08-04 | Failure ownership became explicit, default `broker`; before it each failure was rejected and also copied to `failed_messages`. Publisher confirms aborted the publish with `Unhandled basic.ack`. A broker NACK failed later publishes. `rabbitmq:consume` did not start on Laravel 13. A dead pooled channel gave `No channel available` under Octane |
| `1.4.1` | 2026-08-04 | `ack()` and `reject()` throw `SettlementException` on failure; before it they returned as if the broker had settled the delivery |
| `1.4.2` | 2026-08-04 | The large correctness release; see the next section |
| `1.4.3` | 2026-08-18 | A delayed job was lost when its delay queue had been deleted by `x-expires` and the process skipped the redeclare |
| `1.5.0` | 2026-11-25 | `delivery_limit` for quorum queues. PHP 8.6 in CI. `--num-processes` defaults to `1`. Settlement always targets the delivering channel. A late confirm cannot confirm a newer publish. A repeated channel-creation failure no longer exhausts the pool. Octane request cleanup closes pooled sockets on every request. `laterRaw()` honours the delayed-message plugin. Full Horizon job lifecycle events |

## What `1.4.2` fixed

A service locked below `1.4.2` has each hazard below. None has a configuration workaround.

- **A configured `exchange` lost every job.** The driver declared the exchange in place of the queue and
  never bound them. Publisher confirms acknowledged each lost message.
- **A custom routing-key pattern on the default exchange lost every job.** That included delayed publishes.
- **Every RabbitMQ connection used the settings of the connection named `rabbitmq`.** A second connection
  ran with the first one's exchange, routing keys, queue type, confirms and job class.
- **A numeric `RABBITMQ_*` variable raised a `TypeError`.**
- **On Laravel 13 the worker exited `1` on each graceful stop,** and `--stop-when-empty`,
  `--stop-when-empty-for` and `--max-jobs` never fired.
- **A terminal failure could be rejected before `failed_jobs` was written.**
- **The `RabbitMQ` facade and RPC did not work.**
- **`getConnection()` leaked a pooled connection** on each call, which exhausted the pool under
  `failed.ownership=exchange`.
- **A `consume` worker left deliveries unacknowledged while paused** or in maintenance mode, and hung with
  `--stop-when-empty`.
- **A pooled channel kept confirm mode, an open transaction or a prefetch** from its previous user.
- **Publisher confirms tracked no message,** and the mandatory flag did not exist.
- **Horizon processed a delayed job twice.**
- **A `406` topology mismatch was hidden.**

## Defaults that `1.4.2` and `1.5.0` changed

Review each row before an upgrade crosses the release. Each one changes behaviour.

| Setting | Before | After | Release |
| --- | --- | --- | --- |
| `hosts.heartbeat` | `0` | `60` | `1.4.2` |
| `hosts.connect_timeout`, `options.connect_timeout` | `0`, no bound | `10` | `1.4.2` |
| `options.queue.qos.prefetch_count` | `10` | `1`, applied in consume mode only | `1.4.2` |
| `pool.lazy` | `false` | `true` | `1.4.2` |
| `delay_queue_granularity` | none | `1000` ms; delays round up | `1.4.2` |
| `laterRaw()` `$attempts` argument | `2` | `0` | `1.4.2` |
| `PoolManager::isHealthy()` | holds `min_connections` | can still serve work | `1.4.2` |
| `connection_name` | overwritten with the transport string | a configurable label | `1.4.2` |
| Failure ownership | reject and copy | `broker` | `1.4.0` |
| `rabbitmq:consume --num-processes` | `2` | `1` | `1.5.0` |

`references/config-keys.md`, section *Keys that do nothing*, lists the keys that `1.4.2` removed and the keys
that it started to honour.

## Upgrade

A package upgrade is a dependency change. `/alaa-upgrade-all-packages` owns an upgrade sweep; this section
states what this package needs.

1. Read the CHANGELOG sections between the locked release and the target.
2. Record the running topology: exchanges, queues, bindings, queue arguments and policies.
3. When the service sets `RABBITMQ_EXCHANGE` and the upgrade crosses `1.4.2`: compare each hand-made
   binding with the binding the driver will create, and look for jobs that were lost before the upgrade.
4. When the upgrade crosses `1.4.0` and the service reads the `failed_messages` copy: drain that queue, then
   either point dashboards, alerts and replay tooling at the dead-letter queue, or set
   `RABBITMQ_FAILED_OWNERSHIP=exchange` and remove the dead-letter exchange from the source queue.
5. When a worker relied on two forked processes and the upgrade crosses `1.5.0`: pass `--num-processes=2`
   or scale with the process manager.
6. Check each alert keyed on a worker exit code. A graceful stop now exits `0`.
7. Update the package:

   ```bash
   composer require iamfarhad/laravel-rabbitmq:^<target-version> --with-all-dependencies
   ```

8. Bring the application's `<repo>/config/rabbitmq.php` up to the new package file. Upstream's step is
   `vendor:publish` with `--force`, followed by a diff review. That command overwrites custom connection,
   exchange, queue, dead-letter and TLS settings, so run it only on a file that version control tracks, and
   restore each custom setting from the diff before you commit.
9. Test against a staging broker, then run one job through each worker command the service uses:

   ```bash
   php artisan queue:work rabbitmq --queue=default --once
   php artisan rabbitmq:consume --queue=default --num-processes=1 --once
   ```

10. Restart every worker. A `406` warning in the log after the restart is a topology mismatch;
    `references/failures-and-diagnosis.md` states the action.

After a PHP version change, rebuild the image and confirm `ext-amqp` in the new runtime. Before a RabbitMQ
upgrade, confirm the queue types in use and the delayed-message plugin's support for the new broker.

## Roll back

1. Stop the workers.
2. Restore the previous package version and the previous config file.
3. Run `php artisan config:clear`.
4. Restart the workers.
5. Confirm that no message is stuck unacknowledged or in a dead-letter queue.

## Migrate from another driver

From a database, Redis, SQS or sync queue: install the extension and the package, publish the config, run
one job with `queue:work rabbitmq --once`, then move workers queue by queue. Keep the old workers until the
old queues are empty.

From `vladimir-yuldashev/laravel-queue-rabbitmq`: this package is not a drop-in replacement for each config
key or extension point.

| Concept | Setting in this driver |
| --- | --- |
| Host, port, user, password, vhost | `RABBITMQ_HOST`, `RABBITMQ_PORT`, `RABBITMQ_USER`, `RABBITMQ_PASSWORD`, `RABBITMQ_VHOST` |
| Queue name | `RABBITMQ_QUEUE` |
| Exchange, type, routing key | `RABBITMQ_EXCHANGE`, `RABBITMQ_EXCHANGE_TYPE`, `RABBITMQ_EXCHANGE_ROUTING_KEY` |
| TLS | `RABBITMQ_SECURE`, or `transport`, with `options.ssl_options` |
| Dead-lettering | `RABBITMQ_REROUTE_FAILED`, `RABBITMQ_FAILED_EXCHANGE`, `RABBITMQ_FAILED_ROUTING_KEY` |
| Quorum, lazy, priority | `RABBITMQ_QUEUE_QUORUM`, `RABBITMQ_QUEUE_LAZY`, `RABBITMQ_QUEUE_MAX_PRIORITY`, or the per-queue keys |

Differences that change behaviour:

- The transport is native `ext-amqp`. Each runtime and each CI image needs the extension.
- `rabbitmq:consume` defaults to `poll` mode here. Pass `--consume-mode=consume` for pushed delivery.
- This driver can emit `x-delivery-limit`, enable publisher confirms, and bind a configured exchange.
  Each rule that `/alaa-laravel-job-rabbitmq` derives from the other driver's lack of those features does
  not carry over; re-decide it with the owner named in `references/ownership-boundary.md`.
- The connection name stays `rabbitmq`.

Whether a service moves from one driver to the other is a design decision; run `/alaa-system-design` when
its trigger applies.
