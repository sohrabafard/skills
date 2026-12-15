# Failure, Load, And Deprecation Contract

Use this file whenever a task adds or changes an outbound call between Ala services, a retry, a
timeout, a connection pool, an ingress admission decision, or the lifecycle of any contract surface
this skill defines.

This file owns the **Ala numbers and the wire behaviour**. It does not own the doctrine: why a timeout
exists, how to shape a backoff curve, what a circuit breaker is for, or how to run an error budget all
belong to `/alaa-reliability-sla`. Read that skill for the reasoning
and this file for the values a service must actually ship. Load `/alaa-data-layer` for pool mechanics
inside a driver, and `/alaa-async-messaging` for broker prefetch, acknowledgement, and DLQ mechanics.

The event and code names used below are owned by `20-operational-and-observability-contract.md`. The
metric families are owned by `24-metric-registry.md`. Do not restate either here.

## Request deadline

One deadline covers the synchronous request chain, is created once at the edge, and every waiting hop spends from it.
A deadline each service invents for itself is not a deadline: three hops each allowing five seconds allow
fifteen, and the client that gave up after two is no longer there to receive any of it.

For work crossing a persisted durable-ownership boundary, apply
`alaa-reliability-sla references/10-deadlines-and-timeouts.md`: it owns acceptance despite a lost receipt,
separate bounded execution, business validity/cancellation, and disposition. The header below bounds the
request wait; it defines no job expiry, broker TTL, or record retention and adds no worker deadline header.

### The gateway originates it

- The gateway sets the header `X-Request-Deadline-Ms` on **every** inbound request it forwards, product and
  operational alike. The value is a positive integer count of milliseconds remaining.
- `GATEWAY_REQUEST_DEADLINE_MS` controls the gateway's total HTTP budget. Its default and minimum are
  `max(90000 ms, authorization-path minimum budget + longest routed backend HTTP budget)`. The authorization path keeps its
  `30000 ms` budget, so the default backend budget gives `100000 ms`.
  Authorization runs before the product backend, so these budgets add rather than overlap.
  The authorization path is Gateway -> authz-sidecar -> authz-openfga. Preserve larger explicit runtime
  values; align any configured value below this minimum during adoption.
- A route whose backend budget exceeds that total gets a per-route budget in the gateway's service contract
  (`gatewayPolicy.routeBudgets`, `<service>/<workload>: {defaultMs, env}`). The one container variable named by
  `env` sets both that route's `timeout server` and the `X-Request-Deadline-Ms` it forwards. Today one route has
  one: `wa/wa-api`, variable `GATEWAY_WA_READ_DEADLINE_MS`. The backend declares its own handler budgets and
  deploy raises the two together; for `wa-api` these are the nine `WA_API_READ_BUDGET_*` keys, each a duration
  between 1 s and 600 s that fails boot when invalid, and the gateway value is the largest of them plus the
  backend's write margin and the gateway's own margin.
- The gateway is the **only** component that originates this header. A service does not create one, a client
  cannot supply one, and the gateway strips any inbound `X-Request-Deadline-Ms` from a client before routing,
  exactly as it strips every other trusted header. A caller that could set its own deadline could set it to
  an hour and hold a worker for an hour.
- No service adds an environment variable that sets, overrides, or extends the edge deadline. This is the
  same principle the `alaa-go-chi` kit already settled for edge timeouts in its own decision register
  (`docs/change-requests/2026-07-21-kit-bug-remediation-decision-register.md:102-104,955-960`): the gateway
  owns the edge leg, a backend's own timeouts are its handler budget and stay at or below the gateway's, and
  the kit must not add a competing environment variable for a value the gateway owns. A second knob for one
  budget means the two disagree, and the one that loses does so silently.

### Every service decrements it

A service receiving `X-Request-Deadline-Ms` does four things, in this order:

1. **Read it once at ingress** and store the resulting absolute deadline in the same request-scoped context
   that already carries `request_id` and `trace_id` — inside `RequestObservabilityMiddleware` for Laravel,
   or the equivalent top-level middleware. `remaining_ms` is that deadline minus now, and it is what every
   later step reads.
2. **Clamp every request-bound outbound call.** Each outbound attempt's timeout is the smaller of its own default in the
   table below and `remaining_ms`. An unbounded outbound call is a contract violation even when the
   dependency is healthy and even when the deadline header is absent.
3. **Refuse rather than start work that cannot finish.** When `remaining_ms` is at or below zero, or is
   smaller than the next attempt's timeout, the service returns `503` with code `DEPENDENCY_UNAVAILABLE` and
   event `dependency.unavailable` **without making the call**. Starting a call that provably cannot complete
   spends the dependency's capacity to produce a result nobody will read. A Redis call is the exception: step 2 shortens its
   wait, and step 3 refuses it only when `remaining_ms` is at or below zero. A cache read, store or flush is never refused:
   with no time left the service skips it, a skipped read is a miss and a skipped flush is a failed flush.
4. **Forward the decremented value.** Every outbound internal HTTP call carries `X-Request-Deadline-Ms` set
   to the current `remaining_ms`, alongside `X-Request-Id` and `traceparent`. Forwarding the value it
   received unchanged restarts the budget at every hop, which is the failure this rule exists to prevent.

**Without a valid header, a backend uses its environment-configurable default total HTTP budget:**
`70000 ms` for public and trusted-internal product routes. Reuse an appropriate existing env key; expose
one when absent. Preserve explicit runtime overrides and deliberately align old configured defaults during
adoption. `/api/ready` retains its `5000 ms` fallback; document route-specific budgets in the route definition.

A valid incoming remaining budget takes precedence over the fallback, subject to an enabled handler ceiling.
Never extend a shorter incoming deadline or restart it at another hop. A backend env key controls its own
handler budget, never the gateway-owned edge deadline.

Authority: owner-ratified decision `alaa-uk1m`, 2026-11-05, including its Gateway HTTP budget amendment. On 2026-12-15 the
owner raised the waits inside one request. The product default of `70000 ms` is derived from them by rule 1 of *The waits inside
one request*, and the gateway value follows from the formula above.
This replaces the earlier backend and gateway HTTP defaults. It does not change dependency, connect, query,
or PgBouncer queue timeouts, and establishes no new database-acquisition guarantee.

### The waits inside one request

The owner decided the Redis waits and the flush attempts on 2026-12-15; the total is derived by rule 1. Every input is a
fixed number from env. Do not derive a value from the time that is left in a request; the clamp of step 2 above already
shortens a wait at run time.

Each value below is an input or a derived value (owner, 2026-12-15). An operator sets an input; declare it as a release
input under *Deploy-time environment contract* in `15-deployment-and-runtime-contract.md`. The derived-value bullet
of *Hard contract rule* in this skill's `SKILL.md` owns how a derived value is set; its formula is the rule named here.

- **Inputs:** the waits in the table except the total; the PostgreSQL acquire budget; the authorization-path budget; the
  connect and server timeout of the gateway authorization hop; the body-wait limit; each backend's largest handler budget and
  write margin; the gateway margin; the `preStop` sleep.
- **Derived:** the total HTTP budget of a backend (rule 1); the total gateway budget and a route budget of its own (rule 4);
  the gateway hard stop (rule 6); the termination grace period of the gateway (rule 6); `PUBLIC_ROUTE_TIMEOUT` (rule 7).

| Wait | Default |
|---|---|
| Total HTTP budget of a product request | `70000 ms`, derived |
| One Redis command that is not a cache read or a cache flush | `20000 ms` |
| Cache wait: Redis wait of one cache read, store or flush attempt | `5000 ms` |
| Attempts of one cache flush, in Go and in Laravel | 3 |
| Pause in which a process skips the cache after a Redis failure | `30000 ms` |
| Connection to Redis | `1000 ms` |

An explicit shorter bound of one dependency stays, such as the decision cache of `authz-sidecar`.

A route with a budget of its own keeps it, and the defaults above do not apply to it. Today that is only `wa/wa-api`, whose
report reads have their own budget (*The gateway originates it* above). It is the longest route budget of the gateway, so
rules 6 and 7 follow it: a WA report is never cut (owner, 2026-12-15). A new route with its own
budget follows the same rules.

The service refuses to start when its own values break rule 1, 2 or 3, and a test proves each refusal. The release render of
the gateway and of deploy checks rules 4 to 7, also with a test.

1. Redis command + (1 + flush attempts) x cache wait + PostgreSQL acquire budget (*Pool wait*) + `10000 ms` for the query and
   the response is at most the total HTTP budget. With the defaults, 20 + 20 + 20 + 10 = 70 s. The attempts bound the whole
   flush, whatever the number of commands that its keys need. Rule 1 counts every wait that can happen inside one request.
   A wait that it does not count, such as a broker publish, is a defect: remove the wait from the request, or add it to
   rule 1 with an owner decision. `/alaa-async-messaging` `references/20-publishing-and-the-outbox.md` forbids a broker
   publish inside a request for best-effort work.
2. The cache pause is at least three times the cache wait. Otherwise a silent Redis keeps each worker waiting for most of the
   outage.
3. The HTTP write timeout of the server is above the total HTTP budget, so that a late request can still send its error.
4. The total gateway budget (`GATEWAY_REQUEST_DEADLINE_MS`) is the formula of *The gateway originates it*: at least the
   authorization-path budget plus the backend budget. A route
   budget of its own bounds only the backend leg, because the gateway checks authorization before that leg and forwards the
   route value unchanged. It is the largest handler budget of the backend plus the backend's write margin plus the gateway's
   margin. For `wa/wa-api`: 120 + 10 + 5 = 135 s.
5. The backend budget is at most the termination grace period minus the `preStop` sleep.
6. The gateway hard stop is at least the longest path of one request through the gateway, so that a drain cuts no request
   that is still inside its budget (owner, 2026-12-15). For each route the path is the body wait, plus the bound of the
   authorization check (connect and server timeout of the authorization hop), plus the route budget. The body wait is the
   body-wait limit on a `POST` whose body the authorization sidecar inspects, and 0 on every other route. It is its own
   limit, never `timeout server`: 30 s (owner, 2026-12-15), gateway `authzSidecar.bodyInspection.waitSeconds`, at most
   `timeoutServerSeconds`. The longest path L uses the maximum of the authorization bound: max(30 + 10 + 100, 0 + 10 + 135)
   = 145 s. The hard stop is ceil10(L + 5) = 150 s, and the termination grace period is the `preStop` sleep + the hard stop
   + 5 s = 15 + 150 + 5 = 170 s. HAProxy waits for that body before the authorization check, and `timeout http-request`
   bounds only the headers (gateway `charts/gateway/templates/configmap.yaml`, `http-request wait-for-body`, and
   `docs/errors-events-observability/70-body-inspection-memory.md`). The gateway render checks this rule as invariant I8
   (`charts/gateway/templates/_routeset.tpl`), read at gateway `main` `eeb91b1` on 2026-12-15.
7. `PUBLIC_ROUTE_TIMEOUT` in deploy is at least the gateway hard stop of rule 6, because the router in front of the gateway
   waits for the body, the authorization check and the backend leg together. Deploy derives it as the hard stop: 150 s.

Rule 1 covers one ordinary Redis command, one cache read and one flush. A request that runs more of them against a silent Redis
can end at its deadline.
`95-fleet-conformance.md` records which tools already accept these values.

### The observable

`alaa_requests_deadline_exhausted_total` is a counter, per service, of requests refused under step 3 —
refused for deadline exhaustion without calling the dependency. It is registered in `24-metric-registry.md`
and is emitted by every service that implements this section.

Read it as a two-sided signal, because a permanent zero means one of two very different things and the
distinction is the reason the counter exists: either no service honours the deadline at all, in which case
the mechanism is decorative and the chain is still unbounded, or the budget is so generous that nothing ever
reaches it, in which case `GATEWAY_REQUEST_DEADLINE_MS` should come down within its minimum above. A rising count is the healthy
state to aim at: it means the budget is tight enough to bite and the fleet is shedding work it could not
have finished.

### Fleet state, and it does not weaken the rule

In the 2026-07-25 fleet survey no Ala component implemented any part of this. The gateway now originates the
header (`gateway: charts/gateway/values.yaml`, `requestDeadline`); `95-fleet-conformance.md` records which
services decrement it. A neighbour that does not yet honour the deadline never makes the rule optional.

- A service that receives no valid header applies its own default under the fallback rule above, which is
  the behaviour the fallback exists for.
- Every change that adds or modifies an outbound call implements steps 1 through 4 for that service in the
  same change. A service does not defer them on the grounds that no neighbour has them yet.
- A service that has not yet implemented the deadline still constructs every client with the explicit
  per-attempt timeouts below. Missing the deadline is one gap; an unbounded client is a second, and neither
  excuses the other.
- Per-service status and the migration owner are in `95-fleet-conformance.md`.

## List page-size values

For Ala list routes governed by /alaa-keyset-pagination's `cursor`/`limit` contract, `limit` defaults
to `20` and has a maximum of `100`. A higher maximum requires the route's documented measured reason
and a recorded exception in this contract before use. Prove the route's query at its exact maximum;
an out-of-range limit is rejected, never clamped, under `25-end-to-end-flow-and-boundaries.md`.
These are the existing keyset defaults relocated to their value owner; they establish no current
runtime conformance and add no limit to a distinct admin-offset envelope.

## Outbound timeout defaults

These are the Ala defaults for an internal service-to-service hop. They are configurable per service
through env with the same key names, validated at startup, and a service that raises one records the
reason in its own repository docs.

| Hop | Connect | Per-attempt total | Retries |
|---|---|---|---|
| Backend -> backend internal HTTP | `1000 ms` | `3000 ms` | per the retry budget below |
| Backend -> `auth` trusted identity API | `1000 ms` | `2000 ms` | per the retry budget below |
| Gateway -> `authz-sidecar` / `entitlement-spoa` `HEAD /internal/authz/check` | `500 ms` | `1500 ms` | none |
| `authz-sidecar` -> OpenFGA `check` | within the total | `2000 ms` | none |
| Service -> RabbitMQ publish, waiting for the broker acknowledgement | `1000 ms` | `5000 ms` | per the retry budget below |
| Service -> one `/api/ready` dependency probe | `500 ms` | `2000 ms` | none |
| Service -> Redis, single command | `1000 ms` | `20000 ms` | none |

A cache read has a shorter Redis wait than this row: *The waits inside one request* states both.

The two authorization hops are deploy-tuned defaults, not load-tested constants. The gateway hop is the chart
value `authzSidecar.timeouts.connectMs` and `serverMs` (gateway `charts/gateway/values.yaml`), which the container variables
`GATEWAY_AUTHZ_SIDECAR_CONNECT_TIMEOUT_MS` and `GATEWAY_AUTHZ_SIDECAR_SERVER_TIMEOUT_MS` override, each 1 to 5000 ms; the
sidecar's OpenFGA deadline is `AUTHZ_SIDECAR_OPENFGA_TIMEOUT`. Deploy sets them per environment.

Two hops carry no retry deliberately. The gateway authorization hop is on the critical path of every
protected request and already fails closed with `503 AUTHZ_SERVICE_UNAVAILABLE`, so a retry there
multiplies latency during exactly the incident it would be trying to survive. A readiness probe that
retries reports a dependency as up when it is flapping, which defeats the purpose of the probe.

## Retry budget

A call to an external messaging provider (an SMS gateway, a messenger) follows
`33-outbound-messaging-provider-contract.md` instead of this section and the timeout table above.

- Attempt at most `3` times in total: the first attempt plus at most `2` retries.
- Back off exponentially with full jitter: attempt `n` waits a uniformly random duration between `0` and
  `min(100 ms * 2^(n-1), 2000 ms)`. Never retry with a fixed delay, and never retry with no delay.
- Retry only these outcomes: TCP connect failure, per-attempt timeout, `502`, `503`, `504`, and a
  RabbitMQ publish nack or a closed channel.
- Retry `429` only when the response carries `Retry-After`, and wait exactly that long. Never retry any
  other `4xx`.
- For request-bound calls, stop retrying when `remaining_ms` no longer covers another attempt, even if
  attempts remain. After durable acceptance, apply the bounded execution context and job lifecycle owned
  by `alaa-reliability-sla references/10-deadlines-and-timeouts.md`, not the expired HTTP budget. The
  applicable deadline outranks the attempt count; the retry limits above still apply.
- Emit `dependency.call.failed` with code `DEPENDENCY_CALL_FAILED` for each failed attempt, and
  `dependency.unavailable` with code `DEPENDENCY_UNAVAILABLE` once when the budget is exhausted.
- A retry loop nested inside another retry loop for the same logical call is forbidden: when a client
  library already retries, set the library's retry count to `0` or set this budget to `0`, and record
  which one owns the retry in the calling code.

## Idempotency of a retried call

A call is retried only when repeating it cannot produce a second effect. There is no third option.

- `GET`, `HEAD`, `PUT`, and `DELETE` on an internal route are idempotent by contract and may be retried
  within the budget above.
- An internal `POST` may be retried only when the request carries `Idempotency-Key`: a lowercase UUIDv7
  that is generated once per logical operation and reused byte-for-byte on every retry of it. A new key
  per attempt is a defect, not a retry.
- A receiver of `Idempotency-Key` stores the key with the operation result for at least `24 hours` and
  returns the stored result for a repeat key instead of performing the work again. A receiver that does
  not store keys must reject `Idempotency-Key` with `400`, event `input.validation.failed`, and a code from
  its stable validation code family, rather than accept the header and ignore it.
- A route that cannot be made idempotent records `idempotent: false` in its OpenAPI or route
  documentation, and every caller of it sets its retry budget to `0`. An undocumented route is treated
  as non-idempotent, so it is not retried.
- Notification commands already carry `idempotency_key` inside the canonical envelope; see
  `27-notification-service-contract.md`. Do not add a second idempotency mechanism beside it.

## When a dependency is unreachable

### `auth` unreachable

- A request that only needs the gateway-injected trusted headers continues normally. The backend does
  not call `auth` for identity it already received.
- A request that needs a live `auth` call fails with `503`, code `DEPENDENCY_UNAVAILABLE`, and event
  `dependency.unavailable`. It must not fall back to a local user projection for the answer.
- A local user projection or an immutable request snapshot serves display data only. Using either as an
  authorization or entitlement input while `auth` is unreachable is forbidden, because a stale snapshot
  cannot represent a revocation.
- `/api/ready` reports `auth` as a dependency check only when the service cannot serve any product route
  without it. A service that serves most traffic from trusted headers keeps `auth` out of readiness so a
  transient `auth` failure does not remove the service from rotation.

### `authz-sidecar`, `entitlement-spoa`, or OpenFGA unreachable

- The gateway fails closed with `503` and the `AUTHZ_SERVICE_*` codes in
  `26-request-time-authorization-openfga.md`. The backend is not called.
- A backend must not compensate. It must not call OpenFGA directly (the one exception is the `entitlement-api` `reflector` role, which writes tuples and is not a request path; see `26-request-time-authorization-openfga/70-debugging-and-source-owners.md`), must not allow the request because
  the check could not be reached, and must not cache a previous allow decision to serve a later request.
- The only service permitted to cache an authorization decision is `authz-sidecar`, through its own
  short-TTL decision cache. That cache is not extended to survive an OpenFGA outage.

### The notification broker unreachable

- A producer must not drop the command, must not call `notification` over business HTTP, and must not
  block the user-facing response on broker recovery.
- The producer writes the fully-built canonical envelope to its own durable outbox row in the same
  database transaction as the business change, and a retrying worker publishes from that outbox. This is
  the only approved store-and-forward path.
- Publishing from the outbox uses the retry budget above and then leaves the row for the next worker
  pass. An outbox row is never deleted before the broker acknowledges the publish.
- When the outbox write itself fails, the outcome depends on how the route classifies the notification,
  and the route must classify it: a route documented as `notification: required` fails with `503` and
  code `DEPENDENCY_UNAVAILABLE`; a route documented as `notification: deferred`, which is the default
  when the route says nothing, returns its normal success response and emits `queue.publish.failed` with
  code `QUEUE_PUBLISH_FAILED`.

### An outbox message the broker returns as unroutable

Applies to a message published with `mandatory` that the broker returns as unroutable (no queue is bound
for its type). Status: `95-fleet-conformance.md`.

**Owner ruling, 2026-12-04.** Uniform across `auth`, `content`, and `comment`. The message is never
terminal and consumes no attempt. Its handling must not loop or degrade the system.

**Gate.** Retiring a type needs owner approval; this pack defines no quarantine procedure.

**Engineering choice under the ruling.** Each item is explicitly changeable without a new ruling, uniformly
across the three services:

- An unroutable row is only released, never failed. Every row a relay pass claims ends that pass
  published, failed through the generic failure path for any other cause, or released to a time beyond
  the pass.
- The release delay is `min(cap, max(60, age / 2))` seconds. `age` is measured from the row's `created_at`.
  `cap` is `OUTBOX_RETRY_MAX_DELAY_SECONDS`, default `600`.
- A pass makes at most one broker call per unbound type. It then holds every due pending row of that type
  together, so rows of bound types are not starved. Releasing page by page starved them at 100k held rows.
- A pass emits one aggregated log per unbound type. Sentry capture timing is in
  `alaa-observability-soc references/60-sentry-and-profiling.md`.
- In-memory dedupe cannot hold an outage episode when each relay pass is a new process: such a relay keeps the
  episode state in durable data.
- Alert on `alaa_outbox_oldest_age_seconds`, measured from `created_at`, at about 15 minutes.
- An unroutable return is counted on `alaa_queue_messages_published_total` (`24-metric-registry.md`) with
  outcome `unroutable`. The counting unit and the other outcome values differ per service
  (`95-fleet-conformance.md`).
- Each code stays, because codes are append-only: `OUTBOX_EVENT_CONSUMER_UNBOUND` (`auth`) and
  `OUTBOX_PUBLISH_UNROUTABLE` (`comment`). `content`'s code is pending.

### Redis, ClickHouse, or another optional dependency unreachable

- A dependency marked `required: false` in the `/api/ready` envelope must not fail a product request when
  it is unreachable. The service serves the request without it and emits `dependency.call.failed`.
- A cache miss caused by an unreachable cache is served from the origin, bounded by the same request
  deadline. A cache outage must not turn into an unbounded origin stampede: at most one origin
  computation per cache key is in flight per instance, and later callers for the same key wait for it
  until the deadline rather than starting their own.

### Freshness of cached answers

Each cache has its own **freshness budget**: the longest time that its answer may stay wrong after the data changed. No
fleet-wide value exists, because the harm of an old answer differs between services and between caches of one service.

1. The owner of the service classifies every consumer of the answer, and decides the budget from the harm that an old
   answer does to the most sensitive one. Without that decision no delay is approved.
2. The registry row of the cache in `29-redis-key-registry.md` records the budget, the reason for the cache and the TTL.
   Never copy the budget or the TTL of another cache.
3. The TTL is a runtime setting of that cache. `/alaa-data-layer`
   `references/40-redis-verification-and-anti-patterns.md`, section *Cache tags*, decides from the TTL and the budget how
   the flush is delivered.

Authorization decisions at the gateway have no freshness budget here; the gateway rules above govern them.

## Concurrency and load

### Bounded connection pool

Every service bounds the PostgreSQL server connections it can open. An unbounded or default-unbounded
bound is a contract violation, because the shared Ala Postgres in `15-deployment-and-runtime-contract.md`
is a shared resource and one service's burst becomes every service's outage. The path to PostgreSQL
decides where the bound sits: read the rule for a direct connection or the rule for PgBouncer, never both.

PgBouncer facts in this section come from <https://www.pgbouncer.org/config.html> and
<https://www.pgbouncer.org/features.html>, read 2026-12-07. Re-read both before you change a value here.

#### Fleet ceiling

- The server connections of every VM, replica and pooler, summed, stay at or below `80%` of the target
  PostgreSQL `max_connections`. The rest is headroom for administration, migrations and diagnosis.
- Source: owner decision D-RT-12, 2026-10-10, which replaced the earlier `60%` cap
  (`deploy: docs/rfc/0011-mesh-145d79be-consolidated-delivery.md`). The deploy capacity checker enforces
  it (`deploy: scripts/lib/postgres_budget.py`, `deploy: scripts/lib/central_fleet_capacity.py`, read
  2026-12-07).
- Count as that checker counts. A pooler adds its instance count times the sum of its per-database server
  maxima. A direct consumer adds its instance count times its per-container maximum. A client behind a
  pooler adds nothing. A reserve adds its connections once. An instance count includes rollout overlap.
- Worker, queue-consumer and Job containers count against the same ceiling.

#### Direct connection to PostgreSQL

- Each application container has an explicit maximum. Defaults: `100` connections for a Laravel or PHP
  container, and `25` for a Go service.
- The maximum is env-controlled per consumer and set at deploy with no rebuild. The defaults are
  deliberately generous so that deploy can lower them to fit the target database.
- A PHP or Octane container has no in-process pool: each worker holds one PDO connection per connection
  name. Its connection count is the worker count times the connection names in use, so bound the worker
  count to keep that product at or below the maximum.
- A Go service bounds its connections in process with `pgxpool`. On the `alaa-go-chi` kit the keys are
  `PG_MAX_CONNS` and `PG_ACQUIRE_TIMEOUT`.
- `replicas * per-container maximum`, summed over every VM or host that runs the service, enters the fleet
  ceiling. When a scale-up would breach the ceiling, lower the per-container maximum in the same change
  instead of raising replicas alone.
- Worker and queue-consumer containers get their own explicit maximum. A consumer that inherits the HTTP
  default silently doubles the fleet's connection footprint.

#### Through PgBouncer in transaction mode

- The PostgreSQL bound belongs to the pooler, not to the application. One pooler instance opens at most
  `max_db_connections` server connections per database. Where that is `0` (unlimited), it opens at most
  `default_pool_size`, or the per-database `pool_size`, per user/database pair. That maximum times the
  pooler instances enters the fleet ceiling.
- A Laravel or PHP container behind the pooler needs no per-container connection ceiling, and its worker
  count may grow with no change to the PostgreSQL budget. Its client connections are limited only by the
  pooler's `max_client_conn` and by file descriptors. Keep the client connections of all containers at
  or below `max_client_conn` of the pooler instances they reach, and raise the pooler's file descriptor
  limit when you raise `max_client_conn`.
- A Go service still bounds its connections in process, because `pgxpool` holds client connections
  whatever the pooler does. Never apply the PHP rule to a Go service. The correct `PG_MAX_CONNS` behind
  PgBouncer is `NEEDS_CONFIRMATION` by the owner: the sources read here do not settle it. Until the owner
  decides, keep `PG_MAX_CONNS` explicit; the direct default of `25` stays in force.

#### Pool wait

- The pooler's `query_wait_timeout` defaults to `20` seconds. The operator sets it at deploy with no image
  build. Never leave the upstream default of `120` seconds, and never set `0`, which queues a client
  without limit. When the wait expires, PgBouncer disconnects the client.
- An application's connection-acquire budget is at least the pooler wait, and it is capped by the remaining
  request deadline. A shorter budget fails a request that the pooler would still have served.
- Default acquire budget: `20000 ms` through PgBouncer. On a direct connection the in-process pool keeps
  the `10000 ms` default.
- On timeout the request fails with `503`, code `DEPENDENCY_UNAVAILABLE`, and event
  `dependency.unavailable`. An unbounded acquire wait converts a slow database into an exhausted worker
  pool.

#### PostgreSQL features under transaction pooling

Under transaction pooling a server connection returns to the pool when the transaction ends, so the next
transaction can run on another connection. The features page marks these as never working in that mode.
Never use them on a pooled connection; run a task that needs one on a direct connection.

- `SET` and `RESET`
- `LISTEN` (`NOTIFY` works)
- session-level advisory locks (a transaction-level advisory lock ends at commit and is not in that list)
- a `WITH HOLD` cursor
- SQL-level `PREPARE` and `DEALLOCATE`
- a temporary table with `PRESERVE ROWS` or `DELETE ROWS`; only `ON COMMIT DROP` works
- the `LOAD` statement

One exception to the `SET` rule (owner decision, 2026-12-08, relayed by the content session): a Laravel or
PHP service may keep `'schema' => 'public'` on its `pgsql` connection. With that key, Laravel's
`PostgresConnector::configureSearchPath` runs `set search_path to "public"` at connect. All three
conditions hold:

1. The value is exactly `public`.
2. No schema is ever named after the service's database role. Reason: a PgBouncer pool is per
   user/database pair, so the leaked `SET` reaches only that service's own server connections, and there it
   equals the effective default.
3. The statement stays. Reason: in transaction mode PgBouncer assigns a server connection on the first
   statement, and this statement puts that wait inside the window that `DatabaseConnectionAcquireGuard`
   measures. Without it the guard bounds only connect and login.

Every other `SET` on a pooled connection stays forbidden.

Protocol-level prepared statements work only when the pooler's `max_prepared_statements` is above `0`.
`/alaa-data-layer` `references/30-concurrency-projections-and-pooling.md` owns the query-side mechanics
and the kit linter.

#### Lifetime and observables

- Go services set `ConnMaxLifetime` to `30m` and `ConnMaxIdleTime` to `5m` so a rolling infra change
  drains old connections instead of holding them.
- `alaa_db_pool_in_use` and `alaa_db_pool_idle` are already registered in `24-metric-registry.md`. A
  service that bounds its pool without exporting them has no way to prove the bound is right.

### Bounded message consumers

Every broker consumer sets an explicit prefetch and an explicit concurrency bound before it consumes its
first message. A consumer that inherits its client library's default accepts an unbounded number of
unacknowledged deliveries, so one slow handler pulls the queue's working set into one process's memory and
the broker stops redelivering those messages to healthy consumers.

- The prefetch value and its tuning belong to `/alaa-async-messaging`. What this file requires is that a
  value is set explicitly, in committed configuration or at the consumer construction site, for every
  consumer.
- A shared consumer abstraction — a kit, a base class, a runner — exposes prefetch as a required
  construction parameter, not an optional one. An abstraction that offers no way to set it makes every
  service built on it unbounded at once, so the fix belongs in the abstraction, not in each service.
- Worker and consumer containers carry their own explicit database pool maximum, under the pool rule above.

Observable that decides compliance: for every consumer in the repository, a committed configuration value or
a construction argument sets prefetch, and the consumer's construction site shows it. A consumer abstraction
whose public API has no prefetch parameter fails this rule for the abstraction and for every service using
it.

### Shed versus queue at ingress

One rule decides: **synchronous ingress sheds, asynchronous work queues.** A service never holds a
user-facing request waiting for capacity, and never discards work that has to survive.

- Each service sets a maximum number of in-flight product requests per container. The Ala default is the
  container's worker count, which means no application-level queue beyond the runtime's own accept
  backlog.
- When in-flight requests are at the maximum, a further product request is shed immediately with `503`,
  header `Retry-After: 1`, and event `request.shed` with code `REQUEST_SHED`. It is not queued, and it
  does not wait.
- One owner exception (owner decision, 2026-12-08,
  `entitlement-api: docs/decisions/2026-12-08-admission-cache-and-pooler-bound.md`; contract
  `entitlement-api: docs/contracts/entitlement-api/rate-limits.md`): an Entitlement API heavy-route request
  that the in-flight cap admitted waits at its admission gates. The gates are the per-requester rate bucket,
  the per-identity cap, the heavy slot, the effective-access slot and the HTTP explain per-requester bucket.
  The wait lasts up to `ENTITLEMENT_API_HEAVY_ADMISSION_WAIT` (default `5 s`), capped by the request
  deadline. Then the request gets `429` `HEAVY_QUERY_RATE_LIMITED` with `Retry-After: 1`
  (`entitlement-api: internal/httpserver/effective_access.go`, `heavyQueryRetryAfterSeconds`). The in-flight
  cap still sheds at once with `503`. The process-wide explain buckets still refuse at once with `429`. The
  gRPC explain still refuses at once.
- `/api/health` and `/api/ready` are never shed. Shedding readiness makes an overloaded service look
  dead to the orchestrator and turns load into a restart loop.
- Work that must survive gains persisted durable ownership before an application acceptance receipt is
  returned. The receipt reports acceptance, not completion or a broker acknowledgement. Apply the
  lifecycle reference above for lost responses and overload before versus after acceptance. Never make a
  product request wait on a queue in order to avoid shedding it.
- `alaa_http_requests_in_flight` is the observable that proves the limit is set correctly, and
  `alaa_queue_backlog` is the observable for the queued path. Both are registered in `24-metric-registry.md`.
- Consumer-side prefetch and concurrency are bounded under `Bounded message consumers` above; their values,
  tuning, and DLQ mechanics belong to `/alaa-async-messaging`.

### No rate limit keyed on client IP

Owner decision 2026-11-12 (gateway Beads issue `alaa-2nv79`), fleet-wide. No component rate-limits or throttles by
client IP: not the gateway, not any backend service. A client IP is a best guess and decides nothing about
admission; `30-trusted-ingress-and-laravel-contract.md` owns how it is derived. The gateway keeps its
rate-limit infrastructure in the chart, disabled, so a later policy change can enable it by a chart-values change.

## Deprecating a contract surface

A contract surface is a route, a header name, an event name, a machine-readable code, a response or
envelope field, a metric name, a permission name, a queue name, or a routing key that this skill
defines. Removing or renaming one follows this procedure. There is no informal path.

1. **Announce and date it in one change.** In the reference file of this skill that owns the surface, add
   `Deprecated <YYYY-MM-DD>, removed after <YYYY-MM-DD>` beside the surface, and add the replacement
   surface next to it. A deprecation with no recorded removal date is not a deprecation.
2. **Keep the old surface working for the whole window.** Both surfaces are served, and every first-party
   producer switches to the replacement inside the window.
3. **Window minimums, measured from the announcement date.** `90 days` for a surface a public client can
   observe: a public route, a public response field, a public header, or a public error code. `30 days`
   for a surface only first-party services observe: a trusted header, an event or code name, a metric
   name, a queue name, a routing key, or an envelope field alias. `0 days` for a surface this skill marks
   `reserved`, because no production consumer is wired to it yet.
4. **Notify these three, in the same change as step 1.** The owning reference file in this skill; the
   owning repository's release notes through the `service-ci-kit` semantic-release path, marked as a
   deprecation; and an issue in every consuming repository named for that surface in the service map in
   `10-core-service-contract.md` or in the per-service matrix in `27-notification-service-contract.md`.
5. **Remove only when both conditions hold.** The window has ended, and every consumer named in step 4
   emits or consumes the replacement. Removal deletes the old surface together with its compatibility
   code, tests, docs, and API artifacts in one change; leaving compatibility code behind after removal is
   the defect this step exists to prevent.
6. **Extending a window rewrites the recorded date.** Update the removal date in the owning reference
   file and say why. A window that passes silently with the surface still present is contract drift and is
   reported as a blocker.

Emergency removal for a security defect skips the window, and only the window. Steps 1, 4, and 5 still
apply, and the recorded removal date is the date of the change.

### Recorded exceptions

An exception is one named change with a date and a reason. It suspends no clause of the procedure for
anything else, and a later change may not cite it as precedent without being added here.

- **2026-07-29 — the `gateway` error-code rename to UPPER_SNAKE runs no window.** The platform owner
  decided that the gateway will not serve a legacy lowercase spelling alongside the new one, and that
  clients move in lockstep once the backend services and the gateway are final. The reason the 90-day
  public window does not apply: the fleet is pre-GA and every consumer of these codes is first-party and
  released together, so the window would protect no consumer that exists. Steps 1, 4, and 5 of the
  procedure still apply — announce and date it, notify the three, and remove the old spelling together with
  its compatibility code, tests, docs, and API artifacts in one change. This exception covers that one
  rename and no other surface.

- **2026-10-21 — Auth user identity, first affected production release pending.** The user confirmed that
  none of the affected services has production data or a production release and the fleet is preparing its
  first release. For this user-identity migration only, coordinated breaking API, proto, event, queue,
  schema, and deterministic-seed changes may ship together without a default 90-day window, dual publish,
  dual header, or accept-both identity mode solely to protect nonexistent production consumers. This is
  not general permission for a service implementation: explicit plan-only/read-only requests remain
  read-only, and execution or destructive reset of development databases, queues, sessions/tokens, caches,
  or derived OpenFGA state needs explicit scope and environment authority. Each implementation plan names
  the disposition for those resources. If an owner reports a real external consumer or protected data,
  stop and apply the ordinary compatibility procedure. This exception expires at the first affected
  production release; later incompatible identity changes use the ordinary procedure.
