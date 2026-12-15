# Pool and Octane

Read this when you size or debug the connection pool, publish from an Octane worker, configure several
broker hosts, or read `rabbitmq:pool-stats`. All facts are for release `1.5.0`, and they come from upstream
documentation and the CHANGELOG; this skill did not read the pool classes as code.
`references/config-keys.md` lists each key, variable and default.

## What the pool is

- Each PHP process holds its own pool of AMQP connections and channels. `pool.max_connections` is a limit
  for one process, not for a host or a service. Size it from the number of worker processes.
- Channels are multiplexed onto a connection, up to `pool.max_channels_per_connection`. A publisher usually
  needs one connection.
- `pool.min_connections` is clamped to `pool.max_connections`.
- With `pool.health_check_enabled`, the pool sweeps idle channels and connections each
  `pool.health_check_interval` seconds.

## Lazy or pre-warmed

- The pool reads `pool.lazy` and falls back to `hosts.lazy`. Both default to `true`: the first queue
  operation opens the first connection.
- With lazy off, resolving the queue connection opens `pool.min_connections` sockets. That happens in each
  artisan command and in each request, including one that publishes nothing.
- Set `RABBITMQ_LAZY_POOL=false` only for a long-lived worker process whose first job must not pay for the
  connect.

## Recovery

- The pool detects a dead channel or connection when it is next used and replaces it. No setting is needed.
- Declare, publish, purge, delete and size operations retry on a fresh channel, with bounded and jittered
  exponential backoff, when the channel's connection died.
- A broker-reported semantic error, such as `404` or `406`, is never retried. It surfaces at once.
- `ack` and `reject` act only on the channel that delivered the message. The driver never retries a delivery
  tag on a replacement channel; `references/failures-and-diagnosis.md` states the consequence.
- A channel-creation failure is retried once on a fresh connection.

## Connection attempts and several hosts

- A connection attempt is bounded by `connect_timeout` and retried up to `pool.max_retries` times with
  bounded, jittered exponential backoff. This skill did not verify how that backoff uses `pool.retry_delay`.
- With a host list, the driver shuffles the hosts for each attempt, so concurrent workers do not all start
  on one node. A retry moves to the next host. Each configured host gets at least one attempt, also when
  `pool.max_retries` is lower than the host count.
- These waits add up. `SKILL.md` constraint 10 names the owner of the request-path rule.

## Octane

An Octane worker lives for many requests, so a pooled connection is eventually closed under it: a broker
restart, an idle disconnect, a load-balancer timeout or missed heartbeats. Recovery above handles each case.

- `octane.reset_on_request` `false`, the default, keeps the pool across requests. Recovery is automatic.
- `octane.reset_on_request` `true` closes the pooled sockets after each request. Each request then pays for
  a new connect. The listener is registered only when Octane classes are available.
- Keep the heartbeat lower than every idle timeout between the application and the broker.
- For a publishing Octane worker, set the read timeout to at least twice the heartbeat.
- Upstream's Octane example uses heartbeat `30`, read timeout `60`, write timeout `10`, connect timeout `5`
  and health-check interval `10`. These are upstream examples, not Ala values.

Cross-request state, memory drift and the reset contract of an Octane worker belong to
`/alaa-octane-performance`.

## `rabbitmq:pool-stats`

```bash
php artisan rabbitmq:pool-stats [connection] [--json] [--watch --interval=5]
```

The command reports the pool of the artisan process that runs it. It does not see the pool inside a worker
or an Octane process. `PoolManager::isHealthy()` means that the pool can still serve work, not that it holds
`pool.min_connections` connections.

## `Connection pool exhausted`

| Cause | Check |
| --- | --- |
| A release before `1.4.2` with `failed.ownership=exchange`: each failed job leaked one connection | The locked version |
| A release before `1.5.0`: each repeated channel-creation failure leaked one connection, and the process never recovered | The locked version; a broker or proxy that accepts the connection and refuses the channel |
| The process really needs more connections than `pool.max_connections` | The number of concurrent publishers inside one process |
