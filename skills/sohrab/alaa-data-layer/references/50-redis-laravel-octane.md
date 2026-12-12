# Redis in Laravel 13 + Octane (integration, processing, and degraded mode)

Read this when a Laravel service running under Octane adds or changes Redis usage: cache, locks, rate limits,
counters, dedupe, or sessions. The shared availability contract, cache key shape, TTL discipline, invalidation
policy, and the definition of done are in `40-redis-verification-and-anti-patterns.md`; this file adds the Laravel
and Octane mechanics and does not restate them.

Framework-version baseline recorded 2026-07 and **not re-verified in this session**: Laravel 13.x, phpredis 6.3.x,
predis 3.5.x, Redis server 8.x. Every framework API named below — `Cache::flexible`, `Cache::memo`, the `failover`
store, the `CacheFailedOver` event, `Cache::funnel`, `Cache::withoutOverlapping`, `Cache::restoreLock` — is
confirmed present in the service's installed version before it is written into code, through
`references/source-map.md`. Reason: a cache API that does not exist in the installed version fails at runtime on
the first request that reaches it, not at deploy.

Policy difference against the Go lane: in Laravel, Redis serves both database-read caching and processing
primitives — locks, rate limits, counters, dedupe, sessions, queues. A Go service on `alaa-go-chi` caches database
reads only; see `51-redis-golang.md`.

## Step 0 — repository-pattern gate (mandatory, before any caching)

Do not add Redis caching to a service until the repository pattern is complete for the domain being cached.
Reason: caching layered on scattered Eloquent calls cannot be invalidated correctly, because the call sites that
bypass the repository also bypass the invalidation, and readers then see a mix of fresh and stale rows with no
error raised anywhere.

Verify all four in the actual repository, by reading the code, before writing any cache code:

1. Every domain read and write used by the feature goes through a repository class
   (`<Store><Domain>Repository`, e.g. `PostgresCommentRepository`) behind an interface
   (e.g. `CommentRepositoryInterface`).
2. The interface is bound in a service provider `register()` method.
3. No controller and no service calls an Eloquent model or `DB::` directly for that domain.
4. Repository methods accept and return DTOs or models, not raw request arrays.

When any check fails: stop, report the gap, and complete the repository layer first through
`/alaa-laravel-architecture` for layering and binding and `/alaa-php-clean-code`
for the repository policy and the decorator pattern. Add caching afterwards.

- Do: `CommentRepositoryInterface` → `PostgresCommentRepository` → add a `CachedCommentRepository` decorator, so
  caching is one bounded class, and one listener flushes its tags.
- Do not: scatter `Cache::remember()` through controllers and services while some paths still query the model
  directly.

## Client and connection baseline

- Use **phpredis** (`REDIS_CLIENT=phpredis`) in production and under Octane. Use predis only where the extension
  cannot be installed.
- Configure client-level retry with jitter in `config/database.php`: `max_retries`, `backoff_algorithm`
  (`decorrelated_jitter`), `backoff_base`, `backoff_cap`. This is what absorbs a transient drop and a
  worker-recycle reconnect. How many retries and how much backoff is
  `/alaa-reliability-sla` `references/20-retries.md` for the doctrine, and `alaa-services-contract`
  `references/22-failure-load-and-deprecation-contract.md` for the values.
- Generate a new tag id for each attempt of the `SET NX` that creates a cache tag, whatever the client settings are. In
  laravel/framework 13.46.0, `Connection::isRetryable` does not resend a `SET` that has options, but `command_retries`
  above zero does (read 2026-12-12). Whether phpredis `max_retries` resends it is not verified. Keep `command_retries` at
  zero, and prove the `max_retries` behaviour or set it to zero, on the connection that creates tags.
- Set explicit `timeout` (connect) and `read_timeout`; the driver defaults are far longer than any request budget.
  The values are the contract file's.
- Use **separate Redis connections**, and separate logical databases or instances, for cache, sessions, queues, and
  locks. Reason: a `FLUSHDB` or an eviction storm on one concern must not destroy the others.
- Set `prefix` per application and environment. An unprefixed keyspace shared between services produces
  cross-service key collisions that read as data corruption.
- With phpredis, prefer `options.serializer = igbinary` or msgpack, and compression for large payloads. Keep the
  payload small regardless: identifiers and DTO arrays, not object graphs.
- The cache instance's eviction policy is `allkeys-lru` or `allkeys-lfu`. Never set an evicting policy on an
  instance that also holds queues or locks, because eviction there silently drops work.

## Boot and register discipline

Redis connections in Laravel are lazy: nothing connects until first use. The classic outage is a service provider
that touches cache or Redis during bootstrap — with Redis down, every request throws, and under Octane the worker
crash-loops before serving anything.

Before adding provider wiring, apply `/alaa-laravel-architecture`
`references/20-composition-and-boot.md`: it owns the no-I/O `register()`/`boot()` boundary.
Read cached flags and settings at first use inside the consuming class, with fallback and a per-request memo;
moving the read into a `booting` callback or catching its failure still performs I/O during boot.

## Where cache logic lives — a decorator over the repository

The caching seam is a decorator implementing the same repository interface:

```php
final class CachedCommentRepository implements CommentRepositoryInterface
{
    public function __construct(
        private readonly CommentRepositoryInterface $inner, // PostgresCommentRepository
        private readonly TagCache $cache,
        private readonly CommentCacheKeys $keys, // builds registered entry and tag keys
        private readonly int $ttlSeconds,        // from configuration
    ) {}

    public function findByPublicId(string $projectId, string $publicId): ?CommentDto
    {
        return $this->cache->remember(
            $this->keys->comment($projectId, $publicId),
            tags: [$this->keys->commentTag($projectId, $publicId)],
            ttlSeconds: $this->ttlSeconds,
            load: fn () => $this->inner->findByPublicId($projectId, $publicId),
        );
    }

    public function update(CommentDto $dto): void
    {
        $this->inner->update($dto); // no flush here; the listener owns it
    }
}
```

`TagCache` is the port for the two operations in `40-redis-verification-and-anti-patterns.md`, section *Cache tags*. No
shared Laravel package implements it yet (2026-12-12). Until one exists, the service implements the port once, for all
its repositories.

Bind it in the provider so callers stay unchanged:

```php
$this->app->bind(CommentRepositoryInterface::class, function ($app) {
    return new CachedCommentRepository(
        $app->make(PostgresCommentRepository::class),
        $app->make(TagCache::class),
        $app->make(CommentCacheKeys::class),
        config('comment.cache_ttl_seconds'),
    );
});
```

Rules:

- Postgres stays the source of truth. The decorator contains no business logic and composes no queries.
- A write method writes to the database and touches no cache key. The listener in *Invalidation and flush discipline*
  flushes.
- Key shape follows `40-redis-verification-and-anti-patterns.md`.
- The degraded mode lives in the `TagCache` implementation: when Redis throws, it runs `load` and stores nothing.
- `TagCache::remember` runs `load` and stores nothing while the connection has an open transaction
  (`DB::transactionLevel() > 0`), because the read can then see uncommitted or older data. On a connection with a read
  replica, `load` reads from the write connection.

## Cache-aside and stampede control

- Default read: `TagCache::remember` inside the decorator. `Cache::remember` and `Cache::flexible` compare no tag id, so
  use them only for an answer that no write invalidates before its TTL.
- Hot keys of that kind with tolerable staleness: `Cache::flexible(key, [fresh, stale], fn)` serves stale inside the
  window and refreshes after the response, which removes the synchronous recompute storm.
- Must-be-fresh expensive keys: dogpile control with `Cache::lock("build:{key}", ttl)->block(...)` or
  `Cache::withoutOverlapping(...)`; losers wait or serve the previous value.
- Same-request re-reads: `Cache::memo()`, a per-request memo that resets per Octane request.
- Spread the expiry of wide fan-out keys with jitter; the jitter value belongs to `alaa-services-contract`
  `references/22-failure-load-and-deprecation-contract.md`, per the TTL rule in
  `40-redis-verification-and-anti-patterns.md`.
- Never use Laravel `Cache::tags()` as the invalidation of an answer. Its Redis flush deletes the entry keys that the tag
  lists at that moment, and it does not fence a late write: a request that read Postgres before the flush stores its old
  answer after it. Use the tags of `40-redis-verification-and-anti-patterns.md`. Source: `RedisTaggedCache::flush` in
  laravel/framework 13.46.0, read 2026-12-12.

## Redis beyond query caching (allowed in Laravel)

Unlike the Go lane, a Laravel service may use Redis for processing primitives, under the same degraded-mode duty:

- **Atomic locks**: `Cache::lock()` with owner tokens; pass `$lock->owner()` to a queued job and
  `Cache::restoreLock()` there; `$lock->refresh()` extends mid-run. Use them for short critical sections only.
- **Rate limiting**: the `RateLimiter` facade with `'limiter' => 'redis'` in `config/cache.php`; on a
  high-concurrency endpoint rely on the atomic return of `increment()` or `attempt()`. Concurrency caps:
  `Cache::funnel()`. Overlap guards: `Cache::withoutOverlapping()`.
- **Idempotency and dedupe**: `Cache::add($idempotencyKey, ..., $ttl)` at the edge; a side effect involving money,
  legal record, or audit additionally needs a database unique constraint, because a Redis key can be evicted.
- **Counters, presence, ephemeral state**: acceptable with a TTL and a tenant-scoped key, never as the only copy
  of a business fact.
- **Sessions and queues**: Redis is a valid backend. Queue and Horizon decisions belong to `/alaa-async-messaging`,
  and Horizon is forbidden for RabbitMQ workers per `/alaa-laravel-job-rabbitmq`.

## Invalidation and flush discipline

Invalidate precisely and on events; never flush globally. The policy is in
`40-redis-verification-and-anti-patterns.md`; the Laravel mechanics are:

- The service raises one domain event for each write that changes a cached answer. The event implements
  `ShouldDispatchAfterCommit`, so Laravel delivers it after the commit and drops it on a rollback.
- One listener maps the event to tags and flushes them. It stays synchronous and catches its own Redis error, because the
  write is already committed and must not fail.
- Laravel drops the event when the commit itself throws, and the outcome is then unknown. When the closure finished and
  the outermost `DB::transaction` threw, raise the event again outside the transaction, then rethrow.
- Raise the event explicitly in the service. A query-builder `update()` or `delete()` fires no Eloquent model event.

```php
final readonly class CommentChanged implements ShouldDispatchAfterCommit
{
    public function __construct(public string $projectId, public string $publicId) {}
}

final readonly class FlushCommentCache
{
    public function __construct(private TagCache $cache, private CommentCacheKeys $keys) {}

    public function handle(CommentChanged $event): void
    {
        try {
            $this->cache->flush([$this->keys->commentTag($event->projectId, $event->publicId)]);
        } catch (\Throwable $e) {
            report($e); // best effort: the entry TTL bounds the stale time
        }
    }
}

// In the service, inside the write transaction:
DB::transaction(function () use ($dto): void {
    $this->comments->update($dto);
    event(new CommentChanged($dto->projectId, $dto->publicId));
});
```

- This best-effort listener is enough only for an entry TTL inside the freshness budget. For a longer TTL, apply the
  *Freshness rule* of `40-redis-verification-and-anti-patterns.md`.
- Do not: `Cache::flush()`, `FLUSHDB`, or `FLUSHALL` in production code or a deploy script. On a shared instance
  that wipes sessions, locks, and other services' data, and the cold-cache stampede that follows can take the
  database down.
- A deploy that changes a cached shape gives the entry key a new version segment. It does not flush.

## Degraded mode — keep serving when Redis is down

The service keeps serving, slower, with Redis completely unreachable. The obligation and the fail-open versus
fail-closed question are in `40-redis-verification-and-anti-patterns.md`; below is how Laravel implements it.

1. **Cache**: set the default store to the `failover` driver — `CACHE_STORE=failover` with ordered stores such as
   `['redis', 'array']`, or `['redis', 'database', 'array']` where a database cache table exists. On failure
   Laravel moves down the list and fires `Illuminate\Cache\Events\CacheFailedOver`. Subscribe to that event and
   emit the fallback signal; a silent failover is an outage nobody is measuring.
2. **What failover does not cover**, each handled explicitly:
   - Raw `Redis::` facade calls, locks, and a Redis-backed `RateLimiter` still throw `RedisException` or
     `Predis\...\ConnectionException`. Wrap them, and decide per call site with the fail-open versus fail-closed
     question in `40-…`: a rate limiter in front of an ordinary endpoint fails open and emits a signal; a limiter
     guarding an abuse-critical surface fails closed and the decision is reviewed by `/alaa-security-review`;
     a lock that guards correctness is additionally backed by a database constraint.
   - Sessions on Redis: an outage logs every user out or returns `500`. Either accept it and record that in the
     service's runbook, or keep sessions on another store.
   - Queues on Redis: producers throw on dispatch. Decide per job whether the dispatch falls back to an outbox row
     or the failure surfaces. A RabbitMQ-backed service is unaffected.
3. **Cache fallback**: the `TagCache` implementation catches a Redis or decoding error around its own cache calls and
   runs `load` once, so a cache error never reaches the caller. Keep `load` outside the `try`: a database error is
   not a cache error, and catching it would run the query twice.

```php
try {
    $lookup = $this->lookup($key, $tags); // MGET, then SET NX for each missing tag
} catch (\Throwable $e) {          // connection refused, timeout, serialization
    report($e);                     // once per burst; emit the fallback signal
    return $load();                 // direct DB read — the service stays up
}
```

   A failed store after the load is caught and reported the same way, and the loaded answer is returned. The `failover`
   store of item 1 does not fit tags: its stores hold different ids, so `TagCache` uses the Redis store directly.

4. **Fail fast, not slow**: short connect and read timeouts plus phpredis retry with decorrelated jitter, so a
   hanging Redis costs milliseconds per request rather than seconds. Whether a long outage additionally warrants a
   breaker, and how to shape it, is `/alaa-reliability-sla`
   `references/30-breakers-and-bulkheads.md`; the values are `alaa-services-contract` `references/22-…`.
5. **Boot safety**: with the boot and register discipline above, a Redis outage cannot stop a worker from booting.
6. **Recovery**: lazy connections and the failover order restore caching automatically. Expect a cold-cache
   stampede; `Cache::flexible` and dogpile locks on hot keys are what keep the database standing during warm-up.
7. **Bound the origin load**: `alaa-services-contract` `references/22-failure-load-and-deprecation-contract.md`
   requires at most one origin computation per cache key in flight per instance, with later callers waiting on it
   until the deadline. That is what makes "fall back to the database" safe at production concurrency.

## Octane-specific rules

- Connections live as long as the worker. Do not capture a `Redis` or connection object inside your own
  singletons; resolve through the facade or manager per use, so client retry and reconnect logic applies after a
  worker recycle.
- Octane can leave Redis connections lingering after request termination (laravel/octane#1094). Watch
  `connected_clients`; if it grows with uptime, add a `RequestTerminated`/`OperationTerminated` listener that
  disconnects the Redis manager, mirroring the commented-out database disconnect in `config/octane.php`.
- Worker recycling via `--max-requests` closes and reopens connections; phpredis `persistent` with `persistent_id`
  reduces the reconnect cost across recycles.
- `workers × connections-per-worker` stays well under the server's `maxclients`, counted across every service
  sharing the instance. The connection ceiling itself is `/alaa-octane-performance`.
- Swoole's `octane` store and `Octane::table()` are per-server, RAM-only complements, never a substitute for the
  shared Redis cache in a multi-replica deployment.
- Never memoize cross-request state in a static or a global as a free cache. That is the Octane state-leak bug
  class, owned by `/alaa-octane-performance`; per-request memoization is `Cache::memo()`, and cross-request
  caching is Redis.

## Definition of done (Laravel + Redis)

In addition to the shared list in `40-redis-verification-and-anti-patterns.md`, report:

1. Repository gate: the evidence that the layer was verified complete, or the gap that was closed first.
2. Placement: which decorators cache which repository methods, and confirmation that no controller or service
   reaches `Cache::` or `Redis::` for domain data.
3. Config: client, retry and backoff values, timeouts, prefix, and the separation of cache, session, queue, and
   lock connections.
4. Invalidation map: each entry key with its tags, and each write path with the event and the tags it flushes.
5. Degraded mode: the failover store order, `CacheFailedOver` alerting, the fail-open or fail-closed decision per
   lock and per limiter, and the result of stopping Redis.
6. Octane: connection growth checked, and no Redis usage in provider `register()` or `boot()`.

Which proof level each claim needs is `/alaa-testing-strategy`
`references/40-proof-strength.md`. The decorator fallback is provable at level 2 with a throwing fake; item 5's
stop-Redis result is level 6 and is produced against a real Redis, stopped and restarted.

## Companion routing

- `/alaa-laravel-architecture` — repository interfaces, binding, layering.
- `/alaa-php-clean-code` — decorator pattern, repository policy, Octane-safe code shape.
- `/alaa-octane-performance` — worker lifecycle, connection ceiling, memory behaviour.
- `/alaa-async-messaging`, `/alaa-laravel-job-rabbitmq` —
  queues, Horizon boundaries, job middleware.
- `/alaa-security-review` — cached data crossing a tenant or trust boundary.
