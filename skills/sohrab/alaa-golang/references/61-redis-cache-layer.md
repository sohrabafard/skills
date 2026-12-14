# Redis Cache Layer

Read this before writing any Redis call. Every rule here is absolute.

Before relying on the kit's client, timeout, retry, pool, TTL, miss or readiness behavior, read `/alaa-data-layer`
`references/51-redis-golang.md`; it owns the dated facts and their source re-verification. This file owns
cache mechanics, not another kit snapshot.

## What Redis is here

**Rule:** Redis holds a copy of data whose source of truth is elsewhere. The database is correct; Redis is fast.

**Rule:** if a value must survive its own expiry, must be readable after a Redis restart, or is the only place a fact
exists, it is not cache and this file does not govern it. Take that design to `/alaa-data-layer` before writing the code.

## Failure behaviour — the two rules that have no exception

**Rule:** a failed cache read is a miss. Read from the source of truth, serve the response, and record the error. The
request succeeds.

**Rule:** a failed cache write is logged and counted, and the request succeeds. The kit's own position is explicit
(`rediskit/doc.go`): a Redis error never fails an already-committed write.

**Forbidden:** returning an error to a client because a Redis call failed. **Forbidden:** any wording that makes this
conditional — no cache is "critical enough" to fail a request, because a cache that can fail a request is a source of
truth wearing a cache's name, and that design belongs to `/alaa-data-layer` before any code is written.

**Forbidden:** a retry loop, a backoff wrapper, or an extended timeout around a kit Redis call. The client already
decided not to retry, and re-adding retries multiplies latency during exactly the incident that the fallback exists
for. **Rule:** pass a context of the request (`45-failure-behavior-at-the-call-site.md` section 2), bound the Redis wait as
`/alaa-data-layer` `references/51-redis-golang.md` states for the kit API that you call, and let the call fail.

**Rule:** service behavior must match the kit's readiness promise in `/alaa-data-layer`
`references/51-redis-golang.md`; a service that cannot serve without Redis contradicts that promise.

## TTL

**Rule:** every write passes a positive TTL chosen for that key's data, not a shared default constant.

**Rule:** add jitter to the TTL of any key written in bulk or written on a schedule, so entries created together do
not expire together.

**Rule:** cache a negative result — a lookup that found nothing — with a TTL shorter than the positive result's, so a
repeated miss does not become a repeated database read.

**Forbidden:** persisting a cache entry with no expiry. If the data must not expire, see the second rule of this file.

## A miss is not an error

**Forbidden:** comparing against `redis.Nil`, string-matching an error message, or treating a miss as a failure to
log. **Rule:** branch on the kit's miss signal, fall through to the source of truth, and record a miss — not an error.

## Where the cache lives

**Rule:** every Redis call sits behind a use case, a repository decorator, or a cache type with its own interface.
**Forbidden:** a Redis client reachable from a handler, a domain package, or a transport package — see
`62-import-direction-and-boundaries.md`.

## Keys

**Rule:** build every key from the template that `/alaa-services-contract` `references/29-redis-key-registry.md` registers for
it, in one function per entity, in the package that owns the cached data. `rediskit.TaggedRead` builds the keys of its own
answers. For any other key on the kit, use `rediskit.NewKeyspace`:

```go
// Boot: profiles, err := rediskit.NewKeyspace("courses-api", appEnv, "user-profile", 1)
//
// Key returns courses-api:<env>:<project_id>:user-profile:<question_hmac>:v1. questionHMAC is the keyed "Entry digest" of
// the registry, because a user id never enters a key in clear.
func (c *ProfileCache) Key(projectID idkit.ID, questionHMAC string) (string, error) {
    return c.profiles.Key(projectID, questionHMAC)
}
```

**Rule:** every key carries a version segment, so a change to the cached value's shape is a new key space rather than
a deserialization failure against stale entries.

**Rule:** every key carries the tenant or project scope of the data it holds. **Forbidden:** a key whose scope comes
from a client-supplied value that was not validated against the caller's identity — that is a cross-tenant read.

**Forbidden:** a key segment built from unvalidated free-text input. **Rule:** key segments are ids, enum values, or
normalized values with a known finite domain; anything else lets a caller mint unlimited keys.

**Forbidden:** logging a whole key when its segments contain user or tenant identifiers. **Rule:** log the key's
prefix and the entity id separately as structured fields.

## Invalidation

`/alaa-data-layer` `references/40-redis-verification-and-anti-patterns.md`, section *Cache tags*, owns how an answer is
stored with tags and flushed. Read it before you cache an answer that a write can change. Then read its
`references/51-redis-golang.md`, section *Cache tags in Go*: it decides from the adapter and the kit version whether the
service uses the tags of `rediskit`, implements them in its own adapter, or upgrades the kit first. The rules below apply
from the moment a service uses tags.

**Rule:** after the commit, the use case raises one in-process event that names what changed. One cache listener turns
the event into tags and flushes them. **Forbidden:** a flush or a key delete in a handler, a use case or a repository.

**Rule:** listing the write paths that change a cached answer, lists and query results included, is part of designing the
write, not a follow-up. Each entry stores the tags it depends on, so the write never enumerates entry keys.

**Forbidden:** a broker event as the only invalidation of data that this service itself writes. Delivery adds a window in
which the cache is wrong. For an answer built from the data of another service, the event of that service is the trigger,
and the consumer flushes only its own tags. The delivery and replay semantics belong to `/alaa-async-messaging`.

## Stampede

**Rule:** when a miss triggers work that is expensive enough to matter under concurrency, suppress duplicate work in
process with `golang.org/x/sync/singleflight`. For an answer with tags, the key is the cache key together with the tag
ids, as *Cache tags* states; for any other answer, it is the cache key. `rediskit.TaggedRead` already does this, so add
nothing around it.

**Rule:** use a Redis lock only when duplicate work across instances is the proven problem, and give it a TTL shorter
than the work it guards. **Forbidden:** a lock whose failure to acquire changes the answer the request returns —
correctness never depends on the lock; only duplicated effort does.

## Security

**Forbidden:** caching a secret, a token, a password, a credential, or a raw trusted header.

**Forbidden:** caching an authorization decision. Permission state changes and revocation must take effect
immediately; a cached "yes" outlives the revocation that should have stopped it. Take whether a decision may be
cached at all to `/alaa-security-review`, and what a service may believe about the trusted
header that decision arrived on to `/alaa-trust-gateway-auth`, before writing code.

## Signals

Before wiring cache telemetry, apply `/alaa-observability-soc` `references/20-instrumentation-gates.md`
section Cache signals for outcomes, latency and label constraints. Names belong to `/alaa-services-contract`;
`/alaa-data-layer` `references/51-redis-golang.md` owns kit wiring and registry-gap handling.

## Tests

**Rule:** a change to cache behaviour is not done until these six cases have tests: hit, miss, expiry, invalidation
after a write, Redis unreachable (the request still succeeds), and a serialization failure (the request still
succeeds).

**Rule:** use a fake for the cache interface in unit tests. Use a real Redis — via the repo's existing container
test setup — only for behaviour that depends on Redis semantics itself: TTL expiry, eviction, lock behaviour, and the
late-write race that *Cache tags* requires proof of.
