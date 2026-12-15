# Redis: the shared contract, verification, and review signatures

Redis is fast and its memory is finite, so keys and TTLs are designed as a schema, not accumulated. This file holds
what is true of Redis in every service on the fleet. The lane files hold the mechanics: Laravel 13 and Octane in
`50-redis-laravel-octane.md`, a Go service on `alaa-go-chi` in `51-redis-golang.md`. Load the one that matches the
service.

## Availability contract (both lanes)

Decide how each Redis use behaves when Redis is slow, flapping, or gone.

- **Treat a Redis cache read error as an ordinary miss.** Load from Postgres through the normal miss path under the
  existing request and database budgets. A failed cache fill returns the origin result. Cache loss alone never
  returns `503` or changes the origin's normal status or response.
- **Keep optional cache loss from blocking the request before the lookup.** Trace boot, middleware, readiness,
  maintenance checks and throttling. Inspect their effective stores, including framework defaults. Keep a
  cache-only probe optional under the `/api/ready` contract in `alaa-services-contract`
  `references/22-failure-load-and-deprecation-contract.md`.
- **Give authoritative controls explicit store bindings and outage policies.** Keep maintenance state and security
  or correctness controls (such as OTP, sessions, protective throttles and locks) independent of the optional
  cache store. Apply each control's own policy on state or store failure. An explicit maintenance state still
  triggers maintenance. Route controls that must deny when they cannot decide to `/alaa-security-review`.
- **Redis calls are bounded so a sick Redis leaves time for Postgres.** A cache read has its own fixed bound, and a
  failure starts a pause in which the process skips the cache. The values are `/alaa-services-contract`
  `references/22-failure-load-and-deprecation-contract.md`, *The waits inside one request*; `51-redis-golang.md` and
  `50-redis-laravel-octane.md` state how to set them. Why a timeout, a retry budget, a backoff, or a breaker exists and
  how to shape it is `/alaa-reliability-sla`. The env keys and defaults for the Redis budgets are
  `60-configuration-and-kit-gaps.md`; observed kit settings and their re-verification are `51-redis-golang.md`. This
  file states no number.
- **Nothing connects to Redis at process start or framework boot as a precondition for serving.** Connections stay
  lazy and probe failures stay non-fatal, so a Redis outage cannot stop workers from booting.
- **Every lock and every limiter states its behaviour when Redis is unreachable, at its call site.** The deciding
  question is `/alaa-reliability-sla`'s: when this dependency cannot answer, does proceeding without it let
  something through that must not get through? Yes makes it a gate that fails closed, and the review belongs to
  `/alaa-security-review`. No makes it a contributor that fails open, under
  `/alaa-reliability-sla`. Correctness-critical exclusion is backed by a database constraint, never by Redis alone.
- **Running without the cache is visible.** Emit the fallback signal; do not let a silent fallback double the
  database load unnoticed. The metric, event, log-field, and error-code names are
  `/alaa-services-contract` `references/24-metric-registry.md`, and when the name you need is not registered
  there you request its registration rather than inventing one. Requirement levels, gates, and alerting are
  `/alaa-observability-soc`.
- **Cold-cache recovery is designed.** After an outage every key is missing at once; the stampede control below is
  what keeps the database standing while it refills.

## Cache key design

Cache keys are namespaced and tenant-aware. Use this shape:

- `{app}:{env}:{tenant}:{resource}:{id}:{version}`
- Example: `comment-service:prod:project_123:thread:01J…:v1`
- The fleet value of each segment, the ACL pattern, and the registry of every service's key templates are
  `/alaa-services-contract` `references/29-redis-key-registry.md`.

Rules:

- Include the tenant in every multi-tenant cache key. A key without it serves one tenant's row to another, and the
  response is a well-formed `200`.
- Include a version segment so a shape change can be rolled out by bumping it instead of by flushing.
- Normalize high-cardinality inputs before they enter a key; a raw URL or user-agent string produces unbounded key
  growth that only shows up as memory pressure weeks later.

## TTL discipline

- Every cache entry has an explicit TTL. `51-redis-golang.md` owns the Go kit's enforcement evidence.
  Reason: an entry with no expiry outlives the truth it copies, and a
  missed invalidation then never heals.
- Use shorter TTLs for volatile data.
- Spread the expiry of wide fan-out keys so they do not all expire in the same second. The jitter value is a
  platform value and belongs to `alaa-services-contract`
  `references/22-failure-load-and-deprecation-contract.md`; request its registration there if it is not yet
  recorded.
- Never cache in a process-level global as a substitute for a keyed entry. Under a long-lived worker that is a
  cross-request state leak, not a cache.

## Invalidation

Every cached key has a named owner and a named invalidation trigger. A key whose trigger cannot be named is not cached.

| The stored answer stops being right because | Use |
|---|---|
| a write changed the data it was built from | cache tags, next section |
| the release changed the shape of the stored value | a new version segment in the entry key; the old entries expire |
| time alone passed, such as `valid_until` | the entry TTL, cut at that moment |

- Never use deletion of entry keys as the only invalidation of data. A request that read Postgres before the delete can
  store its old answer after the delete, and that answer then lives for its whole TTL.
- A version segment or generation that each data change replaces is one coarse tag: it drops every answer under it.
  Keep an existing one when the read path compares it with the value in Postgres that the source transaction wrote.
  For any other case, use tags.
- Never write the fresh value into the cache from the write path. Another write can commit first and store second, and
  its older value then wins.
- No global flush in production code or in a deploy script. On a shared instance it destroys other concerns'
  data, and the cold-cache stampede that follows can take the database down.

## Cache tags

This section is the one fleet rule for dropping a cached answer when its data changes, in every language. It has two
operations: `Remember(key, tags, ttl, load)` and `Flush(tags)`.

A **tag** names one thing that an answer depends on inside one project, for example one user or one role. Its Redis
value is a random id. `/alaa-services-contract` `references/29-redis-key-registry.md` owns the key template, the id
format and the digest, and its section *Cached answers* lists what each service already caches and which tags flush it.
Read that list before you add a cache or an invalidation.

### The mechanism in one view

- **Postgres is the truth.** Redis holds two kinds of keys: entries and tags.
- **An entry** holds one answer and the tag ids that were obtained before its load. **A tag key** holds one random id.
- **A read** is a hit only when every id in the entry equals the current id of its tag. Anything else is a miss, and
  Postgres answers (*Order of operations*).
- **A flush** deletes tag keys only, never entries, so its cost follows the number of tags and not of answers. The dead
  entries end by their TTL.
- **The TTL** bounds the stale time when a flush is lost (*Freshness rule*) or left out on purpose (*Changes that wait for
  the TTL*).
- **Joining loads** saves work. It never makes an answer fresh (*Invariants*).

### Choosing the tags

1. **Tag the values by which the query selects rows,** one tag for each value. Never tag only the rows that it found: a
   row that a later write adds was not among them, so its write would flush nothing.
2. **Use a wide tag only for an answer that depends on everything under it.** Each write under a wide tag drops every
   answer that stores it.
3. **Give a narrow and a wide dependency different kinds.** With one shared key, each write of the wide kind also drops
   the answers that need only the narrow one.
4. **Limit the number of tags of one question.** Each missing tag is a new Redis key, so a question whose length the
   caller controls lets one request create any number of keys. Count the tags of the largest question that the service
   must cache, and set the limit a little above it. Above the limit, answer from Postgres, store nothing and join no
   other load: without tag ids, a join can return an answer read before a flush.

**Example, `entitlement-api`.** The question is which courses a user can reach. The query selects grants by the user, the
user's roles and the user's regions, so the answer stores one tag for each of them. A new grant to one of those roles
flushes it, although that grant did not exist when the answer was stored. A page with a cursor also stores the
project-wide tag, because its cursor is valid only while no grant in the project changes. The largest such question needs
25 tags: one user, 16 roles, seven regions and the project. The limit is therefore 32. It matters for the diagnostic
query, where an administrator can name any number of roles.

### Order of operations

1. **Read.** One `MGET` fetches the entry and the current ids of its tags. The entry is a hit only when every tag id
   stored in it equals the current id of that tag. A missing entry, a missing tag, an unreadable value and a Redis error
   are each a miss.
2. **Fill.** Obtain the id of every tag first. For a missing tag, write a new random id with `SET NX` and an expiry, then
   use the id that Redis holds. Then read the entry again and compare it with those ids, because the request may have
   waited for admission while another request filled the entry. On a second miss, start the Postgres read, and start its
   transaction snapshot after the ids were obtained too. Store the answer together with the tags and the ids obtained
   before the read. When one id cannot be obtained, return the answer and store nothing.
3. **Flush.** Delete the tag keys after the Postgres commit.

Reason for the order: a flush between the fill's first step and its store removes the id. The late entry then carries an
id that no longer exists, so no read accepts it.

- **Tags come before the load.** The caller computes the tags from the request. A tag id obtained after the load started
  reopens the race. An answer whose dependencies are known only from the loaded data needs its own reviewed design.
- **A new id for each attempt.** Never let the client resend the `SET NX` that creates a tag with the same id. Disable the
  automatic retry for that command, or generate a new id for each attempt. Reason: the server can process a late resend
  after a flush. The flushed id is then current again, and a late entry that carries it becomes valid. A retry of a flush
  is safe.
- **A fill may extend the expiry of the tags it uses,** with a command that changes only the expiry, so that a busy
  shared tag does not expire for every entry at once.
- **A superset is allowed.** The caller can obtain ids for more tags than the answer needs, and store only the tags that
  the loaded answer turned out to need. The read then fetches the superset and compares only the tags that the entry
  stores. This is safe because every stored id was obtained before the load. An entry that stores a tag the read did not
  fetch is a miss.

### Invariants

- The fill reads committed data from the primary. It never runs inside an open write transaction. A lagging replica
  breaks the fence, because it can return the old data after the flush.
- The tag key has a finite expiry, at least as long as the longest entry that stores the tag. The early loss of a tag
  causes a miss, never a stale hit.
- A Redis loss, eviction, timeout or bad value never fails a request. The request reads Postgres inside its existing
  admission and concurrency bounds.
- In each process, concurrent requests join one load. The join key is the entry key together with the tag ids obtained
  for that load. With the entry key alone, a request that starts after a flush joins a load that started before the
  commit and gets the old answer. When Redis gives no ids, the join key is the entry key alone; during an outage a joined
  answer can therefore be as old as the load it joined.
- Each joined request leaves at its own deadline. It runs the load again only when the context of the request that started
  the load ended, never because the error is a deadline error. Reason: a refused wait for a pool connection is a deadline
  error too, and every caller would then repeat the load until its own deadline.
- Every entry has a positive, runtime-configurable TTL counted from the start of the read. Cut it at the next moment the
  data changes by time alone, unless the registry row of that cache allows a delay there.
- Everything that changes the answer is in the entry key: project, user or requester, roles, location, permissions,
  filters and page. *Pages with a cursor* adds what a cursor needs.
- The project and the actor come only from the verified gateway context, with the guest exception that
  `/alaa-trust-gateway-auth` states. The permission check runs before the cache lookup.
- A service never reads, writes or flushes the keys of another service.

### Invalidation flow

1. The domain raises an in-process event that names what changed, and its flush runs only after the commit. A rollback
   flushes nothing. A commit whose outcome is unknown flushes too: the write may have landed, and an extra flush only
   costs a miss. If that commit lands after the flush, the delivery in *Freshness rule* bounds the delay. The lane file
   states when the event is raised: Laravel raises it inside the transaction and registers the flush for after the commit
   (`50-redis-laravel-octane.md`, *Invalidation and flush discipline*); Go raises it after the transaction
   (`51-redis-golang.md`).
2. One cache listener turns the event into tags and flushes them. Controllers, handlers and repositories call no flush,
   and the domain knows nothing about Redis.
3. A write that moves a record from one dependency to another flushes the tags of both the old and the new one.
4. Between services, the owner publishes its event through its existing message path, and each consumer flushes only its
   own tags.

**A release that changes a tag key** (its version, kind or digest key) splits the processes: a flush by one release does
not reach the entries of the other. Either the entry TTL is inside the freshness budget, or the new release flushes both
forms until the last old process stops.

### Freshness rule

Each cache has its own freshness budget. `/alaa-services-contract`
`references/22-failure-load-and-deprecation-contract.md`, section *Freshness of cached answers*, states who decides it and
where it is recorded. The entry TTL compared with that budget decides how the flush is delivered:

- **TTL inside the budget:** a best-effort flush after the commit is enough. A failed flush never fails the committed
  write. A lost flush leaves the answer stale for at most the TTL. The service enforces this limit: its configuration
  validation refuses to start with an entry TTL above the budget. A documented limit alone is not enough, because one
  changed setting would silently make the delivery too weak.
  - A failed flush is logged and nothing else. No queued job, handler or later retry repairs it, and the answer stays
    stale until its TTL ends. Reason: a repair job is published inside the request, and that wait cannot be bounded
    below the request budget (`/alaa-async-messaging` `references/20-publishing-and-the-outbox.md`). The registry row
    records this acceptance (`/alaa-services-contract` `references/29-redis-key-registry.md`, *Cached answers*).
  - While Redis is unreachable, reads fall through to the source and serve nothing stale. A stale answer comes from a
    brief or partial failure: the flush fails while the old entry survives, including an outage that ends before the
    TTL. The TTL bounds that case, so it is the case this branch accepts.
  - Evidence: `comment-service` Beads `alaa-4erg4`, owner decision 2026-12-15.
- **TTL above the budget:** record the invalidation in the source transaction and deliver it with retry until it succeeds.
  Prove the budget even with relay lag, Redis recovery and concurrent fills: a Redis failover or restore can bring back a
  deleted tag id, and only the TTL then bounds the stale answer. A generation that the source transaction writes and that
  every read verifies also satisfies this rule.

### Changes that wait for the TTL

A write that changes a cached answer flushes its tags, or the registry row of that answer lists the change as one that waits
for the TTL, with the reason and the owner's decision. A change that the row does not list flushes.

- A change may wait only when the entry TTL is inside the freshness budget of that cache. The typical case is a frequent
  change, such as a counter, whose flush would empty a shared answer all the time.
- Never let a change wait when it must hide or correct content, or when its writer must see it at once.

### Pages with a cursor

Never decode a cursor by hand. Take its validity and its expiry from the verify operation of the paginator that the service
uses. Without such an operation, cache no page that a cursor requests. `/alaa-keyset-pagination` owns the cursor itself.

1. **Key.** The entry key holds the incoming cursor together with the scope, sort, filters, limit and whatever can end the
   cursor before its expiry, such as an order revision or the signing-key set. When a write is what ends the cursor, a tag
   can replace that part of the key, as the project-wide tag does in the example above.
2. **Miss.** Verify the cursor, then read the page. Store only a successful answer, never a cursor error. Cut the entry TTL at
   the remaining life of the incoming cursor, measured when the entry is stored. With no life left, store nothing.
3. **Hit.** Check the permission, then serve. Do not verify the cursor again, and do not renew the TTL. This is safe because
   the key holds the exact cursor and its scope, and the entry ends no later than the cursor.

### Not cache

OTP codes, TOTP proofs, sessions, locks, idempotency records, queues and rate limiters do not use tags.

### Required proof

Each repository that uses tags proves all of these, the first on a real Redis:

1. **The race:** a load starts, the data commits, the tag is flushed, the load stores, and the next read returns the new
   data. A request that starts after the flush, while the old load still runs, also returns the new data.
2. **Write paths:** every write path that changes a cached answer flushes the right tags or is listed in the registry row as
   a change that waits for the TTL. One test enumerates both lists and fails when a path is in neither.
3. **Isolation:** a change for one user leaves the entry of another user valid, and two projects with equal ids share
   nothing.
4. **Degradation:** with Redis down, with a lost tag and with a corrupt entry, the answer is correct and comes from
   Postgres.
5. **Rollback:** a rolled-back write flushes nothing.

### Existing fences to read before you build one

Each already stops a late write. They use one coarse generation or a special case, so copy the order, not the key.

- `authz-sidecar: internal/decisioncache/cache.go` (`Lookup`): one `MGET` of the entry and its three tokens, and tokens
  created before the check runs. It is the closest to this design.
- `auth: app/Repositories/Profile/ProfileCatalogRedisTransport.php`: a generation beside a `Cache::tags` entry. The flush
  writes a new generation because the tag flush alone does not stop a late store.

## Locks

Redis locks bound a short critical section. They are an efficiency device: there is no fencing token, so a holder
paused past its TTL and a new holder can both believe they hold the lock.

- Acquire the lock with `SET key value NX PX <ttl_ms>` and an owner token. Release it with a check of the token
  before the delete.
- The TTL covers the worst-case critical section plus a margin, because a lock that expires mid-work is
  indistinguishable from no lock at all.
- Retry with backoff and jitter; shaping that is `/alaa-reliability-sla` `references/20-retries.md`.
- Document three failure modes at the call site: not acquired, expired mid-work, holder crashed.
- Correctness-critical exclusion lives in Postgres — a unique constraint, or `FOR UPDATE SKIP LOCKED` per
  `30-concurrency-projections-and-pooling.md`.

## Idempotency keys at the edge

- `SET idempo:<key> <result_ref> NX EX <seconds>` gives set-if-absent dedupe at the edge.
- For a side effect involving money, legal record, or audit, the dedupe is additionally enforced by a database
  unique constraint. Reason: a Redis key can be evicted under memory pressure, and an evicted dedupe key means the
  side effect runs twice.

## Rate limiting

- Use a token bucket or a sliding window, and compute it atomically with a Lua script or a known-atomic command
  sequence. A read-then-write limiter under-counts at exactly the concurrency it exists to control.
- Limits are tenant-aware, and user-aware where the surface needs it.
- State the scope, the window or refill rate, and the reject behaviour at the call site. The HTTP status and the
  stable error code for a rejection are `/alaa-services-contract`.

## Memory and eviction safety

- Watch `maxmemory`, the eviction policy, hit rate, evictions, key cardinality, and the largest keys.
- Store identifiers and small DTOs, not object graphs; fetch the rest from the database.
- Cap growth: TTL on every key, normalized keys, trimmed lists and sets.
- Useful commands: `INFO memory`, `MEMORY STATS`, `SCAN 0 MATCH <pattern> COUNT 1000` for sampling, `SLOWLOG GET`.
  Do not run an unbounded `SCAN` or a `KEYS` during peak.

## Definition of done

Report these, and produce the proof rather than describing it. Which level of proof each claim needs is
`/alaa-testing-strategy` `references/40-proof-strength.md`; this file states which
claims need proving.

1. Truth versus projection: which tables are truth, which are derived, and the measured evidence behind any
   deliberate denormalization.
2. The query patterns driving each proposed index, tied to an endpoint or a job.
3. The schema, index, and constraint changes, each tied to a query or an invariant.
4. The migration steps with their lock behaviour, phasing, and rollback, per
   `20-schema-migrations-and-performance.md`.
5. For projections: update strategy, dedupe strategy, and rebuild or refresh strategy.
6. For PgBouncer: the pool mode, the session-state hazards checked, and the prepared-statement stance per
   `30-concurrency-projections-and-pooling.md`.
7. For Redis: key formats, TTLs, the tags of each entry, the write paths that flush them, the changes that wait for
   the TTL, the proof listed in *Cache tags*, the lock and limiter behaviour when Redis is down, and the signals emitted.
8. Verification actually run: `EXPLAIN (ANALYZE, BUFFERS)` for the queries. For cache degradation, interrupt the
   real cache Redis connection with Postgres and required control stores healthy. Start the service and send requests
   through its normal middleware. Verify readiness stays serving, a cache error returns the normal Postgres response,
   and a cache-fill error preserves that response. Restore Redis and verify caching resumes.
9. Exercise deliberate maintenance and each affected authoritative control's own store failure independently.
   Verify the configured response and that a failed control permits no protected effect when its policy requires denial.

## Review signatures

What these look like in a diff, so they are caught before they ship:

- A `try`/`catch` around a cache call whose `catch` rethrows or returns the error to the caller.
- A cache read in a service provider, a constructor, an `init`, or a health-check-free startup path.
- `FLUSHALL`, `FLUSHDB`, or a framework-level cache flush anywhere outside a test.
- `Cache::remember(` or a Redis client call inside a controller, a handler, or a service that also has a
  repository for the same domain — those call sites bypass the tags that the cached repository stores.
- A flush, a `forget` or a Redis `DEL` of a cache key in a controller, a handler, a repository or an open transaction,
  instead of in the after-commit cache listener.
- A tag id obtained after the load started, or an entry stored with ids that were read after the load.
- A cache key literal with no tenant segment and no version segment.
- A `Set` or `SETEX` with no TTL argument, or a TTL computed from a nullable that can reach zero.
- A retry loop around a Redis command on the request path. The exception is the after-commit tag flush: it makes exactly
  the number of attempts of `alaa-services-contract` `references/22-failure-load-and-deprecation-contract.md`, each bounded
  by the cache wait, inside the library or the one adapter. Never resend the `SET NX` that creates a tag with the same id.
- A new index in a migration with no query named in the same change.
- A `CREATE INDEX CONCURRENTLY` inside a transaction-wrapped migration.
- A transaction that performs an HTTP call, publishes to a broker, or sleeps.
