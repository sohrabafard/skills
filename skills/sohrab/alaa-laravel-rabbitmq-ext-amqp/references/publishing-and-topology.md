# Publishing and topology

Read this when you change how a job is published: exchange, routing key, binding, publisher confirms,
transactions, a delayed job, `after_commit`, queue type, or a direct `publishToExchange` or RPC call. All
facts are for release `1.5.0`. `references/config-keys.md` lists each key, variable and default.

Which exchange, queue and routing key a service uses is decided in
`alaa-services-contract references/23-queue-and-exchange-registry.md`. Whether a publish belongs behind an
outbox is decided by `/alaa-async-messaging`. This file states what the driver does with the decision.

## Default exchange

With `exchange` empty, the driver publishes through the default exchange. The broker routes on the literal
queue name. The driver ignores `exchange_routing_key` in this mode, because the default exchange has no other
way to route.

## A configured exchange

With `exchange` non-empty, the driver declares the exchange, declares the queue, and binds the queue to the
exchange with the routing key built from `exchange_routing_key`. `%s` is replaced with the Laravel queue
name: pattern `jobs.%s` and queue `emails` give routing key `jobs.emails`.

- Before you deploy a configured exchange onto a broker that already has a hand-made binding, compare the
  two bindings. Same exchange and same routing key is safe. A second binding on a different routing key
  delivers each job twice.
- `queues.<queue>.bindings` adds bindings on top of the connection-wide one.
- Releases before `1.4.2` never created the binding. `references/versions-and-upgrade.md` states the hazard.

## An unroutable publish

A broker discards a message that no binding matches, and it still acknowledges the publish. Publisher
confirms therefore do not report the loss.

Set both keys to make the loss a reported failure:

```env
RABBITMQ_PUBLISHER_CONFIRMS_ENABLED=true
RABBITMQ_PUBLISHER_CONFIRMS_MANDATORY=true
```

The driver honours `mandatory` only while confirms are enabled, because the `basic.return` handler lives in
the confirm path.

## Publisher confirms

- With confirms enabled, each publish waits for one broker round trip, up to `publisher_confirms.timeout`
  seconds. The timeout is an integer; a fractional value is truncated.
- `Queue::bulk()` confirms the whole batch with one wait.
- A broker NACK fails only the publish it belongs to. It surfaces as an exception from that publish and is
  then cleared.
- A confirm-wait timeout is reported as a failed confirmation.
- Whether a publish path needs a confirm is decided in
  `alaa-async-messaging references/20-publishing-and-the-outbox.md`.

## Transactions

`RabbitQueue::transaction(callable)` wraps AMQP `tx.select`, commit and rollback. A channel cannot be in
confirm mode and transaction mode together, and the driver rejects `transactions.enabled` while publisher
confirms are enabled. An AMQP transaction is not a database transaction and does not replace an outbox.

## Channel state

`confirm.select`, `tx.select` and `basic.qos` change a channel permanently. The driver retires such a
channel when it is released and does not return it to the pool.

## Delayed jobs

`->delay()` and `later()` work with no broker plugin.

- The driver publishes the job to a delay queue named `<queue>.delay.<ttl>`. The message expires there and
  dead-letters back to the target queue. From `1.5.0`, a delay queue behind a `fanout` or `headers` exchange
  dead-letters through the default exchange, so an expired job is not broadcast.
- Each distinct TTL needs its own delay queue. The driver rounds each delay **up** to a multiple of
  `delay_queue_granularity`, so a jittered backoff cannot create an unbounded number of queues. A job never
  fires early. Set the granularity to `1` for exact TTLs.
- A delay queue carries `x-expires`, so the broker deletes it when it is idle. The driver redeclares it
  before that can happen. Releases before `1.4.3` did not; see `references/versions-and-upgrade.md`.
- `delayedSize()` returns `0`. Delay queue names cannot be listed over AMQP, so `queue:monitor` does not see
  delayed jobs.
- For many distinct delays or sub-second delays, enable the broker plugin
  `rabbitmq_delayed_message_exchange` and set `delayed_message.plugin_enabled`. The driver then uses one
  delayed exchange and no delay queue. Before a broker upgrade, confirm that the plugin supports the new
  broker version.
- `later()` honours `after_commit` and `createPayloadUsing()`, as `push()` does.

## Queue type

| Type | Setting | Limit |
| --- | --- | --- |
| Quorum | `quorum`, or `queues.<queue>.quorum` | No `x-max-priority`. The driver omits the priority argument for a quorum queue. Choose quorum or priority for each queue |
| Priority | `queue_max_priority`, or `queues.<queue>.priority` | Classic queues only |
| Lazy | `options.queue.lazy`, or `queues.<queue>.lazy` | RabbitMQ 4.x classic queues are lazy by default and ignore the mode |
| Delivery limit | `delivery_limit` | Quorum queues only; sets `x-delivery-limit` |

Every row is a queue argument. `SKILL.md` constraint 5 states what happens when the queue already exists.
Whether a delivery limit or a dead-letter route is set as an argument or as a broker policy is decided in
`alaa-async-messaging references/10-transport-and-topology.md`.

## Declaring topology ahead of traffic

```bash
php artisan rabbitmq:exchange-declare <name> --type=direct|fanout|topic|headers --durable=1 --auto-delete=0
php artisan rabbitmq:queue-declare <name> --durable=1 --auto-delete=0 --lazy=0 --quorum=0 --priority=<1-255>
```

Each command takes `--connection=<name>`. `rabbitmq:queue-purge` and `rabbitmq:queue-delete` take
`--force` to skip the confirmation; `SKILL.md` constraint 5 limits their use.

## Direct calls

The `RabbitMQ` facade and `Queue::connection('<name>')` expose the driver's `RabbitQueue`:

- `publishToExchange($exchange, $payload, $routingKey, $headers)` publishes one message outside the job path.
- `rpcCall($queue, $message, $headers)` sends a request and waits up to `rpc.timeout` seconds for the reply
  on an exclusive, auto-delete reply queue.
- `size($queue)` returns the ready count from a passive declare, and `0` for a queue that does not exist.
- `queueExists($name)` returns `false` only for a `404`. Every other broker error is thrown.
- `declareQueue`, `declareAdvancedQueue`, `setupDeadLetterExchange`, `purgeQueue` and `deleteQueue` change
  topology.

The facade and RPC did not work before `1.4.2`. Confirm each signature in the installed
`<repo>/vendor/iamfarhad/laravel-rabbitmq/src/RabbitQueue.php` before you call it; this skill read the
method list and not each body.
