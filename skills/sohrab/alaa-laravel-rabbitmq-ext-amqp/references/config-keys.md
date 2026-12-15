# Config keys

Read this when you write or edit a `rabbitmq` connection block, `<repo>/config/rabbitmq.php`, a second
RabbitMQ connection, TLS settings, or any `RABBITMQ_*` variable. Keys, variables and defaults are those of
the package `config/rabbitmq.php` at release `1.5.0`. The installed file under
`<repo>/vendor/iamfarhad/laravel-rabbitmq/config/rabbitmq.php` wins over this table.

Each default below is an upstream default. The value an Ala service sets is owned by
`alaa-services-contract references/22-failure-load-and-deprecation-contract.md`.

## How a setting resolves

- The service provider loads the package file under the root config key `rabbitmq`.
- At `register()` it seeds the connection named `rabbitmq` and each `queue.connections.*` block whose
  `driver` is `rabbitmq`. The seed is a top-level `array_merge`: a connection block that defines `hosts` or
  `options` replaces that whole default subtree in the seeded block.
- At read time `RabbitQueue::connectionConfig()` looks a dot key up in three places, in order: the
  connection in use, the connection named `rabbitmq`, the root `rabbitmq` config. An explicit `null` counts
  as absent. `false` and an empty string count as set.
- Not verified in code: that host, timeout and TLS settings fall back through the same three steps. The
  connection factory reads its own config array. Give a second connection its complete `hosts` block and
  its `options` timeouts.

## Connection

| Key | Variable | Default | Effect |
| --- | --- | --- | --- |
| `queue` | `RABBITMQ_QUEUE` | `default` | Queue used when a dispatch names none |
| `after_commit` | `RABBITMQ_AFTER_COMMIT` | `false` | Laravel `after_commit` behaviour for this connection |
| `worker` | `RABBITMQ_WORKER` | `default` | `horizon` selects the Horizon-aware queue class, and only when Horizon is installed |
| `connection_name` | `RABBITMQ_CONNECTION_NAME` | `APP_NAME`, else `laravel` | Label in the management UI and in `rabbitmqctl list_connections` |
| `hosts.host` | `RABBITMQ_HOST` | `127.0.0.1` | |
| `hosts.port` | `RABBITMQ_PORT` | `5672` | With a non-`tcp` transport and no port set, the factory uses `5671` |
| `hosts.user` | `RABBITMQ_USER` | `guest` | |
| `hosts.password` | `RABBITMQ_PASSWORD` | `guest` | |
| `hosts.vhost` | `RABBITMQ_VHOST` | `/` | |
| `hosts.lazy` | `RABBITMQ_LAZY_CONNECTION` | `true` | Connect on the first queue operation |
| `hosts.heartbeat` | `RABBITMQ_HEARTBEAT_CONNECTION` | `60` | Seconds. `0` lets a broker, load balancer or firewall drop an idle connection, which later fails as `Broken pipe` |
| `hosts.connect_timeout` | `RABBITMQ_CONNECT_TIMEOUT` | `10` | Seconds. `0` means no bound |
| `hosts.read_timeout` | `RABBITMQ_READ_TIMEOUT` | `0` | Seconds. `SKILL.md` constraint 2 states the rule per worker mode |
| `hosts.write_timeout` | `RABBITMQ_WRITE_TIMEOUT` | `0` | Seconds |
| `hosts.secure` | `RABBITMQ_SECURE` | `false` | Legacy switch; `true` maps to the `ssl` transport |

The package defaults to the `guest` account on `/`. Set the user, password and vhost for each deployed
environment from a secret store; the name of the vhost comes from
`alaa-services-contract references/23-queue-and-exchange-registry.md`.

`options.read_timeout`, `options.write_timeout` and `options.connect_timeout` read the same three variables
as the `hosts.*` keys.

### Several hosts

`hosts` accepts one map or a list of maps. With a list, the driver shuffles the hosts for each connection
attempt and cycles to the next host on a retry. `references/pool-and-octane.md` states the retry behaviour.

```php
'hosts' => [
    ['host' => 'rabbitmq-1', 'port' => 5672, 'user' => '...', 'password' => '...', 'vhost' => '...'],
    ['host' => 'rabbitmq-2', 'port' => 5672, 'user' => '...', 'password' => '...', 'vhost' => '...'],
],
```

### TLS

Set `transport` or `protocol`, on the connection or on one host, to `tcp`, `ssl` or `tls`.

| Key | Variable | Default |
| --- | --- | --- |
| `options.ssl_options.cafile` | `RABBITMQ_SSL_CAFILE` | `null` |
| `options.ssl_options.local_cert` | `RABBITMQ_SSL_LOCALCERT` | `null` |
| `options.ssl_options.local_key` | `RABBITMQ_SSL_LOCALKEY` | `null` |
| `options.ssl_options.verify_peer` | `RABBITMQ_SSL_VERIFY_PEER` | `true` |

Before you set `verify_peer` to `false`, apply `/alaa-security-review`: it removes server authentication.

## Publishing and queue type

`references/publishing-and-topology.md` states the behaviour behind each key.

| Key | Variable | Default |
| --- | --- | --- |
| `exchange` | `RABBITMQ_EXCHANGE` | empty: the default exchange |
| `exchange_type` | `RABBITMQ_EXCHANGE_TYPE` | `direct` |
| `exchange_routing_key` | `RABBITMQ_EXCHANGE_ROUTING_KEY` | `%s` |
| `prioritize_delayed` | `RABBITMQ_PRIORITIZE_DELAYED` | `false` |
| `queue_max_priority` | `RABBITMQ_QUEUE_MAX_PRIORITY` | `10` |
| `quorum` | `RABBITMQ_QUEUE_QUORUM` | `false` |
| `delivery_limit` | `RABBITMQ_QUEUE_DELIVERY_LIMIT` | `null`. Sets `x-delivery-limit` on a quorum queue; added in `1.5.0` |
| `options.queue.lazy` | `RABBITMQ_QUEUE_LAZY` | `false`. RabbitMQ 4.x classic queues are lazy by default and ignore `x-queue-mode` |
| `delay_queue_granularity` | `RABBITMQ_DELAY_QUEUE_GRANULARITY` | `1000` ms |
| `delayed_message.plugin_enabled` | `RABBITMQ_DELAYED_PLUGIN_ENABLED` | `false` |
| `delayed_message.exchange` | `RABBITMQ_DELAYED_EXCHANGE` | `delayed` |
| `delayed_message.exchange_type` | `RABBITMQ_DELAYED_EXCHANGE_TYPE` | `direct` |
| `publisher_confirms.enabled` | `RABBITMQ_PUBLISHER_CONFIRMS_ENABLED` | `false` |
| `publisher_confirms.timeout` | `RABBITMQ_PUBLISHER_CONFIRMS_TIMEOUT` | `5` s, cast to an integer |
| `publisher_confirms.mandatory` | `RABBITMQ_PUBLISHER_CONFIRMS_MANDATORY` | `false`. Honoured only while confirms are enabled |
| `transactions.enabled` | `RABBITMQ_TRANSACTIONS_ENABLED` | `false`. Rejected while confirms are enabled |
| `rpc.enabled` | `RABBITMQ_RPC_ENABLED` | `false` |
| `rpc.timeout` | `RABBITMQ_RPC_TIMEOUT` | `30` s |
| `rpc.callback_queue_prefix` | `RABBITMQ_RPC_CALLBACK_PREFIX` | empty: the broker names the reply queue |

## Failure routing

`references/failures-and-diagnosis.md` states the behaviour behind each key.

| Key | Variable | Default |
| --- | --- | --- |
| `reroute_failed` | `RABBITMQ_REROUTE_FAILED` | `false` |
| `failed_exchange` | `RABBITMQ_FAILED_EXCHANGE` | empty |
| `failed_routing_key` | `RABBITMQ_FAILED_ROUTING_KEY` | `%s.failed` |
| `failed.ownership` | `RABBITMQ_FAILED_OWNERSHIP` | `broker` |
| `failed.exchange` | `RABBITMQ_FAILED_MESSAGES_EXCHANGE` | `failed_messages` |
| `dead_letter.enabled` | `RABBITMQ_DLX_ENABLED` | `true` |
| `dead_letter.exchange` | `RABBITMQ_DLX_EXCHANGE` | `dlx` |
| `dead_letter.exchange_type` | `RABBITMQ_DLX_EXCHANGE_TYPE` | `direct` |
| `dead_letter.queue_suffix` | `RABBITMQ_DLX_QUEUE_SUFFIX` | `.dlq` |
| `dead_letter.ttl` | `RABBITMQ_DLX_TTL` | `null`. Retention of dead-lettered messages, in ms |

The `dead_letter.*` keys take effect only through `setupDeadLetterExchange()`.

## Worker

`references/workers.md` states the behaviour behind each key.

| Key | Variable | Default |
| --- | --- | --- |
| `options.queue.consume_mode` | `RABBITMQ_CONSUME_MODE` | `poll` |
| `options.queue.qos.prefetch_count` | `RABBITMQ_PREFETCH_COUNT` | `1` |
| `options.queue.qos.prefetch_size` | `RABBITMQ_PREFETCH_SIZE` | `0` |
| `options.queue.job` | none | `iamfarhad\LaravelRabbitMQ\Jobs\RabbitMQJob` |

## Pool, Octane and backoff

`references/pool-and-octane.md` states the behaviour behind the pool and Octane keys.

| Key | Variable | Default |
| --- | --- | --- |
| `pool.max_connections` | `RABBITMQ_MAX_CONNECTIONS` | `10`, for each process |
| `pool.min_connections` | `RABBITMQ_MIN_CONNECTIONS` | `2`, clamped to the maximum |
| `pool.max_channels_per_connection` | `RABBITMQ_MAX_CHANNELS_PER_CONNECTION` | `100` |
| `pool.max_retries` | `RABBITMQ_MAX_RETRIES` | `3` |
| `pool.retry_delay` | `RABBITMQ_RETRY_DELAY` | `1000` ms |
| `pool.lazy` | `RABBITMQ_LAZY_POOL` | `true` |
| `pool.health_check_enabled` | `RABBITMQ_HEALTH_CHECK_ENABLED` | `true` |
| `pool.health_check_interval` | `RABBITMQ_HEALTH_CHECK_INTERVAL` | `30` s |
| `octane.reset_on_request` | `RABBITMQ_OCTANE_RESET_ON_REQUEST` | `false` |
| `backoff.base_delay` | `RABBITMQ_BACKOFF_BASE_DELAY` | `1000` ms |
| `backoff.max_delay` | `RABBITMQ_BACKOFF_MAX_DELAY` | `60000` ms |
| `backoff.multiplier` | `RABBITMQ_BACKOFF_MULTIPLIER` | `2.0` |
| `backoff.jitter` | `RABBITMQ_BACKOFF_JITTER` | `true` |

The `backoff.*` keys configure the helper that application code gets from `RabbitQueue::getBackoff()`. They
do not set job retry delay. Channel replacement and connection retries use their own bounded backoff and
share only `jitter`.

## One queue

`queues.<queue name>` overrides the connection-wide setting of the same name for that queue. An explicit
per-queue value always wins, so an explicit `false` beats a connection-wide `true`. List only the keys that
differ.

| Key | Meaning |
| --- | --- |
| `durable` | `RABBITMQ_QUEUE_DURABLE`, default `true`, on the shipped `default` entry |
| `auto_delete` | `RABBITMQ_QUEUE_AUTO_DELETE`, default `false`, on the shipped `default` entry |
| `priority` | `null`, or the maximum priority from 1 to 255 |
| `lazy`, `quorum` | Per-queue override of the connection-wide value |
| `arguments` | Extra `x-` arguments passed unchanged to `queue.declare` |
| `bindings` | Extra bindings, each `['exchange' => ..., 'exchange_type' => ..., 'routing_key' => ...]`, added to the connection-wide binding |

## Several RabbitMQ connections

Each `queue.connections.*` block with `driver: rabbitmq` resolves its own exchange, routing keys, queue
type, priorities, publisher confirms, RPC, transaction and job-class settings.

```php
'rabbitmq_analytics' => [
    'driver' => 'rabbitmq',
    'queue' => 'analytics',
    'exchange' => 'analytics-events',
    'quorum' => true,
],
```

- Dispatch with `->onConnection('rabbitmq_analytics')`.
- Each admin command takes `--connection=<name>`; `rabbitmq:pool-stats` takes the name as an argument.
- The `RabbitMQ` facade resolves the default queue connection when its driver is `rabbitmq`, and otherwise
  the connection named `rabbitmq`.

## Keys that do nothing

No code reads these keys. A published config from an older release can still carry them:
`hosts.keepalive`, `options.ssl_options.passphrase`, `options.queue.qos.global`, `queues.*.name`,
`queues.*.exclusive`, `exchanges.*`, `delayed_message.enabled`, `backoff.enabled`.

These keys were ignored before `1.4.2` and take effect from it: `queues.*.durable`,
`queues.*.auto_delete`, `queues.*.bindings`, `dead_letter.queue_suffix`, `dead_letter.ttl`,
`rpc.callback_queue_prefix`. After an upgrade, check that their values in an existing config are intended.
