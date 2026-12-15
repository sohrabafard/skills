# Workers

Read this when you write a worker command, choose poll or consume mode, set a timeout or prefetch, write a
process-manager or Deployment worker entry, enable Horizon mode, or consume a message from a non-Laravel
producer. All facts are for release `1.5.0`.

Every flag value an Ala worker passes is owned by
`alaa-services-contract references/22-failure-load-and-deprecation-contract.md`. The stop and grace-period
relationship is owned by
`alaa-async-messaging references/30-consuming-ack-and-prefetch/60-graceful-stop-and-restarts.md`. This file
states what each flag and mode does in this driver.

## Two commands

- `php artisan queue:work rabbitmq` is Laravel's worker on this connection. It always polls.
- `php artisan rabbitmq:consume` extends Laravel's `WorkCommand`. It adds the consume mode, a consumer tag, a
  priority ceiling and parallel processes.

## `rabbitmq:consume` signature

Verified in `<repo>/vendor/iamfarhad/laravel-rabbitmq/src/Console/ConsumeCommand.php` at `1.5.0`.

| Argument or option | Default | Meaning |
| --- | --- | --- |
| `connection` | the default queue connection | Queue connection to work |
| `--queue=` | the connection's queue | Queue names to work |
| `--consume-mode=` | resolved below | `poll` or `consume` |
| `--num-processes=` | `1` (`2` before `1.5.0`) | Parallel worker processes forked by this command |
| `--consumer-tag=` | generated | Custom consumer tag |
| `--max-priority=` | none | Highest priority level to consume |
| `--name=` | `default` | Consumer name |
| `--tries=` | `1` | Attempts before the job is marked failed |
| `--timeout=` | `60` | Seconds one job may run |
| `--memory=` | `128` | Memory limit in megabytes |
| `--sleep=` | `3` | Seconds to sleep when no job is available |
| `--backoff=`, `--delay=`, `--rest=` | `0` | As in `queue:work` |
| `--max-jobs=`, `--max-time=` | `0` | As in `queue:work` |
| `--once`, `--stop-when-empty`, `--stop-when-empty-for=`, `--force`, `--json` | off | As in `queue:work` |

The consume mode resolves in this order: the `--consume-mode` option, then
`options.queue.consume_mode` of the connection being worked, then the same key of the connection named
`rabbitmq`, then `poll`.

The generated consumer tag is the application name, the consumer name and a random hash, cut to 255
characters.

## Poll or consume

| | `poll` (default) | `consume` |
| --- | --- | --- |
| AMQP primitive | `basic_get`, one round trip for each message | `basic_consume`, the broker pushes |
| Prefetch | not applicable; `basic.qos` does not govern `basic_get` | `prefetch_count`, default `1` |
| Idle queue | the worker sleeps `--sleep` seconds | the worker blocks on the socket |
| `read_timeout` | at least twice the heartbeat | `0` |
| Queues for each process | follows `queue:work` | upstream recommends one queue for each worker process |
| Fit | the closest match to Laravel's worker lifecycle | a hot queue, where polling overhead matters |

Rules specific to `consume` mode:

- `--stop-when-empty` and `--stop-when-empty-for` switch the run to poll mode, and the worker logs the
  reason. `basic_consume` evaluates a stop condition only when a delivery arrives, so an empty queue would
  block the worker indefinitely.
- A delivery that arrives while the worker is paused, or while the application is in maintenance mode, is
  requeued before the worker pauses.
- Keep the job timeout shorter than the time the worker needs for one full prefetch batch. Otherwise the tail
  of each batch is redelivered.

## Parallel processes

With `--num-processes` greater than `1` the command needs `ext-pcntl` and forks that many workers.

- The parent closes its AMQP sockets before it forks, so no child shares a socket.
- The parent forwards `SIGTERM`, `SIGINT` and `SIGQUIT` to each child and waits for all of them.
- The parent exits `1` when any child exits non-zero or ends abnormally.

A deployment that runs one worker process for each container keeps the default `1` and needs no `ext-pcntl`.
Scale such a deployment with the process manager or with replicas.

## Stop and restart

- A graceful stop exits `0`. That covers `SIGTERM`, the memory limit, `queue:restart` and `--max-time`.
  Releases before `1.4.2` exit `1` on each of them under Laravel 13.
- On a failed acknowledgement during shutdown, `RabbitQueue::close()` tolerates the failure, because closing
  the channel lets the broker requeue the delivery.
- Restart every worker after a deploy, a package upgrade or a config change: run `php artisan queue:restart`,
  then restart the process manager, Horizon or the containers. A running worker keeps the old code and the
  old config.
- Upstream's process-manager examples give the worker one hour to finish before a kill: Supervisor
  `stopwaitsecs=3600` with `stopasgroup=true` and `killasgroup=true`, and systemd `TimeoutStopSec=3600` with
  `KillSignal=SIGTERM`. These are upstream examples, not Ala values.

Chart keys, probes and rollout strategy belong to `/alaa-k8s-helm`; Compose and Swarm files belong to
`/alaa-docker-production`; generated runtime files belong to `/service-runtime-kit-governance`.

## What `queue:monitor` sees

Verified in `<repo>/vendor/iamfarhad/laravel-rabbitmq/src/RabbitQueue.php` at `1.5.0`:

| Method | Returns |
| --- | --- |
| `size()`, `pendingSize()` | the ready count from a passive declare; `0` for a queue that does not exist |
| `delayedSize()` | always `0` |
| `reservedSize()` | always `0` |
| `creationTimeOfOldestPendingJob()` | always `null` |

`queue:monitor` is therefore a ready-depth alarm only. Unacknowledged count, oldest-message age and consumer
count come from broker metrics. `alaa-services-contract references/24-metric-registry.md` names those
metrics and `/alaa-observability-soc` sets their requirement level.

## Horizon mode

`RABBITMQ_WORKER=horizon` takes effect only when Horizon is installed. The queue then emits Horizon's
pending, pushed, reserved, deleted, released and failed job events, and `rabbitmq:consume` dispatches
`JobReserved`. Restart the workers after the change. `SKILL.md` constraint 11 names the owner of the decision.

## Messages from another producer

- The driver converts a message whose body is not JSON into a payload array with `raw`, `headers` and
  RabbitMQ metadata.
- Set `options.queue.job` to a class that extends `iamfarhad\LaravelRabbitMQ\Jobs\RabbitMQJob` to process
  such a message.
- The base class exposes `getRawBody()`, `headers()`, `exchangeName()`, `routingKey()`, `deliveryTag()` and
  `getRabbitMQMessage()`.
- A custom class can override the protected `failureOwner()` to choose the failure sink for each job.
- Treat the body and the headers of such a message as untrusted input; `/alaa-security-review` owns that
  boundary.
