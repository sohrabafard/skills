# Redis in a Go service on alaa-go-chi

Read this when a Go service adds or changes Redis usage: a cache in front of a repository read, a lock, an
idempotency key, or a rate limiter.

This file owns the observed facts about the `rediskit` client: its timeout, retry and pool settings, TTL, miss,
readiness and optional mechanisms. They were read from `alaa-go-chi` source on 2026-07-26, and the client
settings again at v1.33.2 on 2026-12-15, not from a design document or a decision log. Re-read the cited file
before repeating a claim; `references/source-map.md` says which claims are version-sensitive. Cache-aside shape,
key naming, serialization, and the Go cache test list are `/alaa-golang` `references/61-redis-cache-layer.md`;
that file is the pattern authority and this one does not restate it.

## Platform policy — cache database reads, not computation

- Use Redis as cache-aside in front of repository database reads: hot lookups, expensive aggregates, high-QPS list
  heads. Postgres stays the only source of truth; `rediskit/doc.go:12-13` defines Redis as cache and
  cross-pod freshness signal, never truth.
- Do not cache function results, rendered payloads, or business computation whose inputs are already in memory. In
  Go the recompute is cheaper than the network hop, and every extra cached shape adds an invalidation liability
  that outlives the person who added it.
- Locks, rate limits, and idempotency keys are separate deliberate uses under `40-redis-verification-and-anti-patterns.md`,
  not caching, and they are not introduced because Redis happens to be wired.
- A Laravel service may additionally use Redis for sessions, queues, and processing primitives; a Go service on
  this kit may not. See `50-redis-laravel-octane.md` for that lane.

## Repository boundary gate

Caching attaches at the repository seam and nowhere else.

1. The read being cached goes through a repository interface owned by the use case — principle P5 in
   `/alaa-golang-clean-code-principles`, which forbids a Redis import in
   `domain` or `application`.
2. The cache lives in a repository decorator or the use case. A handler that imports the Redis client fails this
   gate.
3. When the repository layer is incomplete, finish it first through `/alaa-golang` and add the
   cache afterwards. Reason: a cache in front of a partial repository has call sites that bypass both the read and
   its invalidation, so readers see a mix of fresh and stale rows with no error anywhere.

## Cache tags in Go

`40-redis-verification-and-anti-patterns.md`, section *Cache tags*, owns the rule. The Redis adapter of the service decides
who implements it. The kit facts in this section were read from `alaa-go-chi` v1.33.0 on 2026-12-12.

- **`rediskit` v1.33.0 or later:** use `rediskit.Tags` and `rediskit.TaggedRead`. Write no tag code, and put no
  `singleflight`, retry or second client around them. Before you wire a read or a flush, read
  `alaa-go-chi: docs/rediskit.md`, section *Cache tags*, at the version that `go.mod` pins. It owns the API, the limits,
  the failure table and the way to recognize a commit whose outcome is unknown. Set `TagsConfig.ReadBudget` to the cache
  wait and `TagsConfig.FailureBackoff` to the cache pause of `/alaa-services-contract`
  `references/22-failure-load-and-deprecation-contract.md`, *The waits inside one request*, each from env. Declare each env
  as a release input under that skill's `references/15-deployment-and-runtime-contract.md`, *Deploy-time environment contract*. `ReadBudget` bounds
  the wait for Redis before the load and again at the store. In v1.33.2 it does not bound `Flush`, which tries each chunk of
  1000 keys three times. Give the flush context a timeout of the flush attempts times the cache wait.
- **`rediskit` before v1.33.0:** it has no tags. Adopt them with a kit upgrade through `/alaa-go-chi-development`. Until
  then, keep the current invalidation and add no cached answer that a write must drop before its TTL. Never register a key
  for each user or role in `rediskit.Invalidator`: its keys are a finite set fixed at boot, and they never expire.
- **Another adapter, as in `entitlement-api`:** implement the two operations once, in that adapter.

The wiring below is for an adapter other than `rediskit`. It sends one change from the use case to the flush. The names are
illustrative.

```go
// application: the use case knows the event, not Redis.
type GrantChanged struct {
	ProjectID     uuid.UUID
	Before, After *Grant // nil on create or revoke; a move needs the tags of both
}

type Events interface {
	GrantChanged(ctx context.Context, event GrantChanged)
}

func (s *Service) Replace(ctx context.Context, in ReplaceInput) error {
	var event GrantChanged
	err := s.store.WithTx(ctx, func(ctx context.Context, q Queries) (err error) {
		event, err = replaceGrant(ctx, q, in)
		return err
	})
	if err != nil && !errors.Is(err, ErrCommitOutcomeUnknown) {
		return err // a rollback raises nothing
	}
	s.events.GrantChanged(ctx, event) // after the commit, never inside WithTx
	return err
}

// infrastructure: the one cache listener, connected in the composition root.
func (l *CacheListener) GrantChanged(ctx context.Context, event GrantChanged) {
	ctx, cancel := context.WithTimeout(context.WithoutCancel(ctx), l.flushTimeout)
	defer cancel()
	if err := l.tags.Flush(ctx, tagsFor(event)...); err != nil {
		l.reportFlushFailure(ctx, err) // best effort: the entry TTL bounds the stale time
	}
}
```

- `WithTx` returns `ErrCommitOutcomeUnknown` when the commit got no answer, so that this case flushes too.
- go-redis resends commands by default. Set `MaxRetries: -1` on the client that creates tags.
- The `singleflight` key is the entry key together with the tag ids.
- `context.WithoutCancel` keeps the flush alive when the client disconnects after the commit. The timeout still bounds it.
- `Events` returns no error, because a failed flush never fails a committed write. This is enough only for an entry TTL
  inside the freshness budget. For a longer TTL, apply the *Freshness rule* of
  `40-redis-verification-and-anti-patterns.md`.

## Use the kit client; do not construct your own

`rediskit.NewClient` is the only Redis client a kit consumer builds, from the `Config` that `rediskit.ConfigFrom` returns.
A `REDIS_*` key tunes a budget inside a range that the kit validates at boot; a value outside it stops the start. A query
parameter in the connection URL changes no budget, because `options()` in `rediskit/config.go` overrides it on every
construction. Writing `redis.NewClient(&redis.Options{...})` in a service
therefore produces a second, unreviewed timeout policy on the same shared Redis.

What the kit sets, read from `rediskit/config.go` and `configkit/redisbounds.go`:

| Setting | Default in the kit | Key and accepted range |
|---|---|---|
| DialTimeout | `1s` | `REDIS_DIAL_TIMEOUT`, `100ms` to `10s` |
| ReadTimeout, WriteTimeout, PoolTimeout, and the ceiling of each command | `10s` | `REDIS_CALL_TIMEOUT`, `50ms` to `10s` |
| MaxRetries | `-1`, retries disabled | `REDIS_MAX_RETRIES`, `-1` to `10` |
| PoolSize, MaxIdleConns, MaxActiveConns | `32` | `REDIS_POOL_SIZE`, `1` to `512` |
| MaxConcurrentDials | `4`, or PoolSize when that is smaller | derived from `REDIS_POOL_SIZE` |
| MinRetryBackoff, MaxRetryBackoff | `-1` | none |
| DialerRetries | `1` | none |
| MinIdleConns, ConnMaxIdleTime | never set | none |
| ContextTimeoutEnabled | `true` | none |

The four keys exist from v1.10.0. Before v1.23.0 the call default was `250ms`, so a kit upgrade across that version makes the
fallback slower unless the service bounds its calls. The connection keys are `REDIS_URL`, or `REDIS_HOST`, `REDIS_PORT`,
`REDIS_USER`, `REDIS_PASS` and `REDIS_DB`.

v1.33.2 refuses a `REDIS_CALL_TIMEOUT` above 10 s at boot. The value to set is the `REDIS_CALL_TIMEOUT` row of
`60-configuration-and-kit-gaps.md`.

The kit applies `REDIS_CALL_TIMEOUT` on top of the context of each call, and the shorter of the two governs. A cache read takes
the shorter cache wait of the contract. Set it by the API that you call:

- **`Cache.Get`, `Set`, `Delete`:** pass a child context of the request whose timeout is the cache wait. Run the
  Postgres read on the request context, never on that child.
- **`TaggedRead`:** pass the request context unchanged, because the load runs on it. `ReadBudget` bounds Redis.
- **`CachedRead`:** pass the request context unchanged, because the load runs on it. It has no Redis budget of its own (Beads
  `alaa-o3vb2`, read 2026-12-15), so a service that uses it sets `REDIS_CALL_TIMEOUT` to the cache wait. The one kit client
  then bounds every other Redis command of the service by the cache wait too; record that in the service, and restore the
  value of `60-configuration-and-kit-gaps.md` when the kit gives `CachedRead` its own budget.

## Degraded mode — Redis down must not take the service down

The request path survives a full Redis outage by falling through to Postgres. This is a contract obligation, not a
local preference: `alaa-services-contract` `references/22-failure-load-and-deprecation-contract.md` requires that a
dependency marked `required: false` in `/api/ready` never fails a product request. `rediskit/readiness.go:17`
registers the Redis check at `SeverityDegraded`, so a Redis blip degrades the pod instead of draining it.

1. **Error classification is already done for you.** `rediskit/cache.go:46-58` returns a missing key as a clean miss
   — `(nil, false, nil)` — and returns a transport error to the caller. Do not re-check for `redis.Nil` in the
   decorator; `rediskit/client.go:88-91` has already translated it.
2. **The fallback decision is yours, and it belongs in the decorator.** `rediskit/doc.go:8-10` places what to cache,
   the cache-aside read path, and single-flight policy in consumer domain code. On a transport error the decorator
   reads through the inner repository and records the failure; it never returns the cache error to its caller,
   because that converts a cache outage into a service outage.
3. **Bound the origin load during the outage.** With the cache gone, every read reaches Postgres.
   `22-…` requires at most one origin computation per cache key in flight per instance, with later callers waiting
   on it until the deadline. `rediskit/doc.go:9` assigns that single-flight to consumer domain code, and
   `golang.org/x/sync` is an indirect dependency in `go.mod` today, but the kit imports no `singleflight`, so adopting it is a direct
   dependency addition. Take the package decision to `/alaa-golang`
   `references/40-production-ready-package-catalog.md`. `TaggedRead` already joins the loads of its own answers.
4. **Whether to add a circuit breaker is a doctrine question, not a configuration one.** The kit contains no
   breaker: `gobreaker`, `redsync`, `redis_rate`, `rueidis`, and any `CircuitBreaker` symbol are absent from every
   `.go` file, from `go.mod`, and from `go.sum`. Whether this dependency warrants one, and how to shape it, is
   `/alaa-reliability-sla` `references/30-breakers-and-bulkheads.md`. When the answer is
   yes, decide with `/alaa-go-chi-development` whether it belongs in the kit rather
   than in one service, because a breaker built once per service produces a different outage posture per service on
   one shared Redis.
5. **Never block startup on Redis.** Construct the client at boot and let the first command discover the outage.
   The readiness probe already reports Redis state at degraded severity; a fatal `Ping` in `main` converts a Redis
   outage into a fleet-wide crash loop.
6. **Writes during an outage are best-effort.** A missed `Set` costs a later miss and a missed `Delete` heals when
   the TTL expires, which is the reason `rediskit/cache.go:65-67` rejects a `Set` with a non-positive TTL as
   `ErrMissingTTL` rather than storing it.
7. **Whether the dependency fails open or fails closed is one question, asked once per call site.** When this
   dependency cannot answer, does proceeding without it let something through that must not get through?
   `/alaa-reliability-sla` owns that question and the fail-open contributor case;
   `/alaa-security-review` owns the fail-closed gate case. A cache read is always a
   contributor. A rate limiter in front of an abuse-sensitive surface may not be.

## Observability

Wire the kit's ports rather than defining counters. `rediskit/metrics.go` already registers cache-read outcomes
with a bounded `hit|miss|unstored|error` label (`CacheResult`), transport operation counts and
durations, and pool statistics; `WithCacheMetrics` and the client's metrics option attach them. A parallel
service-local counter double-counts the same event under a second name.

Metric, log-field, event, and error-code names are `/alaa-services-contract`; its
`references/24-metric-registry.md` is the register, and it lists the kit's
`alaa_redis_*` families. Requirement levels, gates, and alerting belong to
`/alaa-observability-soc` `references/20-instrumentation-gates.md`, including its conditional Cache signals
contract. Wire missing outcomes through the verified kit ports or request the missing kit surface; do not
invent a metric name or double-count an outcome already emitted by the kit.

## Locks and rate limits

- A Redis lock is an efficiency device, not a correctness device: it has no fencing token, so a holder paused past
  its TTL and a new holder can both believe they hold it. Correctness-critical exclusion lives in Postgres —
  a unique constraint, or `FOR UPDATE SKIP LOCKED` per `30-concurrency-projections-and-pooling.md`.
- The kit ships no lock and no rate limiter. `redsync` and `redis_rate` are absent from `go.mod` and `go.sum`, so
  either is a new direct dependency; route the package choice to `/alaa-golang`
  `references/40-production-ready-package-catalog.md` and the fail-open or fail-closed decision to the question in
  point 7 above.
- Every lock and every limiter states, at its call site, what happens when Redis is unreachable. A call site that
  does not state it inherits whatever the client library does, which is a decision nobody made.

## Proof this needs before it ships

State the level, then produce it. What counts as a test at each level is
`/alaa-testing-strategy` `references/40-proof-strength.md`; this file states only which level applies.

- The decorator's fallback on a transport error: level 2, a unit test with a fake that returns an error.
- The cache-hit and clean-miss paths, and the flush on each write path: level 2.
- The late-write race of *Cache tags*: level 6, against a real Redis.
- Service behaviour with Redis actually stopped and then restarted: level 6, against a real Redis. A fallback that
  has only been unit-tested is a claim about a fake, not about the service.

## Companion routing

- `/alaa-golang` — `references/61-redis-cache-layer.md` cache-aside authority, `60-…` repository
  seam, `40-…` package catalog.
- `/alaa-golang-clean-code-principles` — P5 ports, P7 idempotency and its
  run-twice proof, P12 boundary tests.
- `/alaa-go-chi-development` — every change to `rediskit` itself, and the change
  requests in `60-configuration-and-kit-gaps.md`.
- `/alaa-reliability-sla` — timeout, retry, breaker, and degradation doctrine.
