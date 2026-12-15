# Redis Key Registry

This file binds the fleet values into the Redis key shape, sets the per-service ACL key pattern, and holds the
registry of key templates. A service that must read, clear, or avoid another service's keys reads this
registry instead of that service's code.

What this file does not own:
- **The key shape and cache design** - the shape `{app}:{env}:{tenant}:{resource}:{id}:{version}`, tenant
  isolation, TTL choice, invalidation, stampede control, locks, limiters, and behaviour while Redis is down -
  are `/alaa-data-layer` `references/40-redis-verification-and-anti-patterns.md`;
  connection and logical-database separation is its `references/50-redis-laravel-octane.md`.
- **The `project_id` value form** - `25-end-to-end-flow-and-boundaries.md`, `Canonical project_id form`.
- **The Redis endpoint** - `15-deployment-and-runtime-contract.md`; **the Redis command timeout** -
  `22-failure-load-and-deprecation-contract.md`; **creating ACL users, TLS, and memory policy** - the deploy
  repository.

## Fleet bindings of the shape

```text
{app}:{env}:{tenant}:{resource}:{id}:{version}
```

- `{app}` is the canonical service identity from `10-core-service-contract.md`, byte for byte (`comment`, not
  the repository name `comment-service`). A hyphen stays a hyphen.
- `{env}` is the service's `APP_ENV` value (`15-deployment-and-runtime-contract.md`), unchanged.
- `{tenant}` is the canonical `project_id`. A key not scoped to a project omits the segment.
- `{id}` may span several `:`-separated segments; `{version}` is `v<major>` and comes last.
- Literal segments are lowercase; words inside one segment join with `-` (`explain-object`). No `{}` hash tag, except as the next bullet allows.
- **Hash-tag exception (owner-approved).** Keys that one multi-key atomic operation (a Lua script or `MULTI`) uses
  together, including a key the script derives from a declared one, share one Redis Cluster hash tag such as
  `{magfa}`. Redis Cluster runs a multi-key script only when all its keys hash to one slot; without the tag the script
  fails with `CROSSSLOT`, the limiter becomes unreadable and SMS sending stops. A key no multi-key operation touches
  with another carries no `{}`.
- A template writes each variable segment as a `<snake_case>` placeholder.

Cache entries live in database 0 of the shared Redis. Sessions, queues, locks, and limiters use a separate
logical database or instance, per `/alaa-data-layer` `50-redis-laravel-octane.md`.

Register templates, not keys:

```text
key written:         content:production:<a project_id>:course:12:v1
template registered: content:<env>:<project_id>:course:<course_id>:v1
```

## Cache tag keys

`/alaa-data-layer` `references/40-redis-verification-and-anti-patterns.md` owns what a cache tag is and the order of
read, fill and flush. This section owns the key, the value and the digest (decided 2026-12-12 for the cache tag design
that the owner approved on that day).

```text
<app>:<env>:<project_id>:cache-tag:<kind>:<tag_id>:v1
```

- **`<kind>`** names the type of thing an answer depends on. Each service has a closed list of kinds, and its registry
  row holds that list. Two dependencies that different writes flush never share a kind.
- **`<tag_id>`** takes exactly one of three forms:
  - the id in clear, when it is a canonical lowercase UUID or a positive decimal integer and does not identify a
    person;
  - the digest below, for every other id, which includes every user id and every free-text key such as a role name;
  - the literal `all`, when the tag covers every record of its kind in the project.
- **Digest.** Lowercase hexadecimal HMAC-SHA256, 64 characters, over four fields in this order: the literal
  `cache-tag`, `<project_id>`, `<kind>`, and the canonical id. Before each field, write its byte length as a
  big-endian unsigned 32-bit integer, then the UTF-8 bytes. The HMAC key is a service secret of at least 32 bytes. Every process that fills
  or flushes the tag uses the same key. An existing service HMAC key is allowed, because the first field separates
  the uses.
- **A tag with no project** omits the `<project_id>` segment, and its digest takes an empty `<project_id>` field.
- **Value.** 128 bits from a cryptographic random source, as 32 lowercase hexadecimal characters. Any other value is a
  miss.
- **TTL.** The registry row states one finite TTL for the tag. `/alaa-data-layer`
  `references/40-redis-verification-and-anti-patterns.md`, section *Invariants*, sets its lower bound.

- **Entry digest.** When the inputs of an answer hold a user id or do not fit a key, the entry key carries
  `<question_hmac>`: the same digest over two fields, the `<resource>` segment and the serialized inputs. The inputs are
  everything besides the project that changes the answer. Request and trace ids change no answer, so leave them out.

Test vector for the digest, which every implementation asserts. The HMAC key is the 32 ASCII bytes
`0123456789abcdef0123456789abcdef`:

```text
project_id  01890000-0000-7000-8000-000000000001
kind        principal-user
id          01890000-0000-7000-8000-000000000002
digest      93d97fbb2e7ea1cf9a4631bb90a6ececb20d10966e7dd2903fd57b7023acdb98
```

## Key rules

- **No PII or secret.** A key never holds a value the never-log list in
  `21-alaa-platform-observability-directive.md` names, a session identifier, or PII such as a mobile
  number or email address, in clear or as a digest an attacker can reverse by enumerating inputs. Keys
  appear in `MONITOR`, slow logs, and memory dumps.
- **Explicit TTL.** Every key is written with a positive TTL, and its registry row states it.
- **Register before use.** Add the template to the registry in the same change that first writes it. A key
  whose template is not registered is a defect in the writing service.
- **ACL.** When the Redis requires AUTH, each service connects as its own Redis ACL user whose key pattern is
  exactly `~<app>:*`; without AUTH no credentials are sent. No service user holds `~*` or `allkeys`. The trailing `:` is required: `~auth*` would also match `authz-sidecar:` keys.

Observable that decides compliance: every Redis client call site writes a key built from a registered
template, under `<app>:<env>:`, with a TTL argument; cache keys sit in database 0.


## Registry

Status: `live` is in code and conforms; `planned` is an accepted design not yet in the main branch of its service; `gap` is live and
non-conforming, with the conforming target. Inventory read from working
trees on 2026-10-10; `authz-sidecar` rows re-read at `ac89ce0` (CACHE-1 P5) and at `c7f5286` (kid segment); the `auth:sms:v1:` and
`auth:totp:` rows re-read at `auth` `8fa95e7` on 2026-10-21 (Phases 5 to 8 are merged into `auth` `main`); the
`entitlement-api` rows read at `dcaf945` on 2026-12-12, and their changes that wait for the TTL at `10f7fb5` on 2026-12-15;
the `comment` rows read at `74b914a` on 2026-12-15 and checked at `main` `a4eece4`.

### Cached answers

One row for each answer that a service caches under cache tags. Read the row before you add a cache, an invalidation or a
write path in that service:

- **The tags already cover what your write changes:** raise the change event of the service, and add nothing else. The
  listener flushes every answer that depends on it. A key delete, a version bump, a shorter TTL or a second cache beside
  it is needless work.
- **The row lists your change under *Changes that wait for the TTL*:** flush nothing for it.
- **A tag is missing:** add its kind to the row and to the listener in the same change.
- **The answer has no row:** decide first whether it is worth caching, then add the row with the code. *Allowed delay* is
  the freshness budget of that cache (`22-failure-load-and-deprecation-contract.md`, *Freshness of cached answers*).

*Changes that wait for the TTL* names each write that changes the answer and flushes nothing, with the reason and the owner's
decision, or `none`. `/alaa-data-layer` `references/40-redis-verification-and-anti-patterns.md`, section *Changes that wait
for the TTL*, decides which change may wait.

**On a failed flush, every row accepts a stale answer until its TTL ends** (owner, 2026-12-15, `comment-service` Beads
`alaa-4erg4`). The service logs the failure, and no job repeats the flush. A row whose TTL is above its *Allowed delay*
names its retried delivery in its service note instead. `/alaa-data-layer`
`references/40-redis-verification-and-anti-patterns.md`, section *Freshness rule*, owns this choice.

Write each key template in full, so that a search for a key finds its row. A cached answer without tags has its row in
*Key templates*.

**`entitlement-api`.** Source: `internal/cache/redis/tag_cache.go`. The service documents its own cache behaviour in
`entitlement-api: docs/contracts/entitlement-api/cache-invalidation.md`; the decision record is
`entitlement-api: docs/decisions/2026-12-12-cache-tags.md`.

| Answer | Key template | Why it is cached | Allowed delay | TTL | Tags stored | Changes that wait for the TTL | Status |
|---|---|---|---|---|---|---|---|
| Effective access: the objects a user can reach | `entitlement-api:<env>:<project_id>:effective:<question_hmac>:v3` | The signed-in course list on the homepage reads it after each login | 60 s; none at a grant's `valid_from` or `valid_until` | `EFFECTIVE_ACCESS_CACHE_TTL`, 60 s, cut at the next validity boundary and at the cursor expiry | One `principal-<type>` for each principal of the request; also `project-grants` on a page with a cursor | (1) Grants written by the bootstrap seed: its process has no Redis (owner's decision: `NEEDS_CONFIRMATION`). (2) `snapshot.project_version` on an answer that fits on one page, when a grant of another principal raises it: a flush would drop the answers of every user in the project (owner's decision: `NEEDS_CONFIRMATION`) | live |
| Explain by user: why a user has access | `entitlement-api:<env>:<project_id>:explain-user:<question_hmac>:v3` | An administrator's diagnostic query that is heavy on PostgreSQL | 60 s, also at `valid_from` and `valid_until` (owner, 2026-12-12) | `EXPLAIN_CACHE_TTL`, 60 s; empty answer `EXPLAIN_NEGATIVE_CACHE_TTL`, 15 s | One `principal-<type>` for each principal of the subject | Grants written by the bootstrap seed: its process has no Redis (owner's decision: `NEEDS_CONFIRMATION`) | live |
| Explain by object: who has access to an object | `entitlement-api:<env>:<project_id>:explain-object:<question_hmac>:v3` | As above | As above | As above | `object-project`, and one `object-<type>` for the object and each of its ancestors | As above | live |

Tag key template: `entitlement-api:<env>:<project_id>:cache-tag:<kind>:<tag_id>:v1`, TTL 3600 s.

| `<kind>` | Names | Flushed after the commit of |
|---|---|---|
| `principal-user`, `principal-role` (both by digest), `principal-country`, `principal-ostan`, `principal-shahrestan`, `principal-bakhsh`, `principal-shahr`, `principal-shobe`, `principal-school` | The user, role or region that a grant is given to | Each change of a grant to that principal. A change that moves a grant flushes the old and the new principal |
| `object-project`, `object-course`, `object-set`, `object-content` | The object that a grant is given on | Each change of a grant on that object or of the object's stored ancestors, for the old and the new object |
| `project-grants`, `<tag_id>` `all` | Every grant of the project | Each grant change in the project. `object-project` is separate: it covers only grants on the project object |

**`comment`** (repository `comment-service`). Read at `74b914a` on branch `feat/comment-type-lists-and-cache-tags` on
2026-12-15; that branch is in `main` since `9cf4d4b`, and the cache files are unchanged at `a4eece4`. Source: `comment-service: app/Support/Cache/CachedAnswer.php` (answers, allowed delay, tag
limits), `app/Support/Cache/CommentCacheTags.php` (tags and the flush of each write), `config/comments.php` (TTLs). The
service documents its own cache behaviour in `comment-service: docs/contracts/comment/cache-invalidation.md`, section
*Service answer cache*. Every entry key is `comment:<env>:<project_id>:<answer>:<question_hmac>:v1`, written through
`alaa/cache-tags-laravel` on the `cache-tags` connection, database 0. The TTL of `<answer>` is
`COMMENT_CACHE_<ANSWER>_TTL_SECONDS`, default and maximum the allowed delay. `COMMENT_ANSWER_CACHE_ENABLED=false` turns
every answer off. A page with a cursor also ends at the cursor expiry.

| Answer | Key template | Why it is cached | Allowed delay | TTL | Tags stored | Changes that wait for the TTL | Status |
|---|---|---|---|---|---|---|---|
| Public `disqus` root pages | `comment:<env>:<project_id>:comment-list:<question_hmac>:v1` | The public comment list of a target | 30 s | `COMMENT_CACHE_COMMENT_LIST_TTL_SECONDS`, 30 s | `public-list` for each of the two root types | A new, published, restored or unhidden root; a new reply shown under its root; like and reply counts; a changed author name (owner's decision, recorded in `CommentCacheTags::changedBy`) | live |
| `disqus` `meta.counts` and `meta.minute_counts` | `comment:<env>:<project_id>:comment-minute-counts:<question_hmac>:v1` | Counted on every list read; one load per host | 30 s | `COMMENT_CACHE_COMMENT_MINUTE_COUNTS_TTL_SECONDS`, 30 s | As `comment-list` | A new, published, restored or unhidden root | live |
| `disqus` replies through `parent_id` | `comment:<env>:<project_id>:comment-replies:<question_hmac>:v1` | Thread expansion | 30 s | `COMMENT_CACHE_COMMENT_REPLIES_TTL_SECONDS`, 30 s | As `comment-list`, and `thread-replies` of the parent | Like and reply counts; a changed author name | live |
| `note` pages and their replies | `comment:<env>:<project_id>:own-target-notes:<question_hmac>:v1` | A user's notes on a target | 180 s | `COMMENT_CACHE_OWN_TARGET_NOTES_TTL_SECONDS`, 180 s | `note-owner` | A changed author name | live |
| `GET /me/notes` | `comment:<env>:<project_id>:own-notes:<question_hmac>:v1` | A user's notes on every target | 180 s | `COMMENT_CACHE_OWN_NOTES_TTL_SECONDS`, 180 s | `note-owner` | none | live |
| `viewer_reaction` on list items | `comment:<env>:<project_id>:viewer-reactions:<question_hmac>:v1` | Read with every list page of a signed-in user | 30 s | `COMMENT_CACHE_VIEWER_REACTIONS_TTL_SECONDS`, 30 s | `viewer-reactions` | none | live |
| Moderation queue pages | `comment:<env>:<project_id>:moderation-queue:<question_hmac>:v1` | The moderators' work list | 30 s | `COMMENT_CACHE_MODERATION_QUEUE_TTL_SECONDS`, 30 s | `queue-status` of the filtered status | A new visible comment; counts such as likes, replies and open flags | live |
| Moderation queue counts | `comment:<env>:<project_id>:moderation-queue-counts:<question_hmac>:v1` | Read with the queue | 30 s | `COMMENT_CACHE_MODERATION_QUEUE_COUNTS_TTL_SECONDS`, 30 s | `queue-status` of each counted status, at most 4 | As the queue pages | live |
| One moderation comment | `comment:<env>:<project_id>:moderation-comment:<question_hmac>:v1` | The moderation detail view | 30 s | `COMMENT_CACHE_MODERATION_COMMENT_TTL_SECONDS`, 30 s | `moderation-comment` | Reply and like counts | live |
| Moderation history | `comment:<env>:<project_id>:moderation-history:<question_hmac>:v1` | The audit trail of a comment | 180 s | `COMMENT_CACHE_MODERATION_HISTORY_TTL_SECONDS`, 180 s | `moderation-history` | none | live |
| Moderation flags | `comment:<env>:<project_id>:moderation-flags:<question_hmac>:v1` | The flag list | 30 s | `COMMENT_CACHE_MODERATION_FLAGS_TTL_SECONDS`, 30 s | `moderation-flags` | A new flag | live |
| Target closure | `comment:<env>:<project_id>:target-closure:<question_hmac>:v1` | Read by every composer of a target | 180 s | `COMMENT_CACHE_TARGET_CLOSURE_TTL_SECONDS`, 180 s | `target-closure` | none | live |
| Moderator roster behind `author_scope=non_moderators` | `comment:<env>:<project_id>:moderator-roster:<question_hmac>:v1` | Read by each filtered queue read | 300 s | `COMMENT_CACHE_MODERATOR_ROSTER_TTL_SECONDS`, 300 s | `moderator-roster` | none | live |
| `GET /moderation/settings` | `comment:<env>:<project_id>:project-settings:<question_hmac>:v1` | Project comment settings for display; the publication decision of a write and the answer of a `PATCH` read PostgreSQL | 180 s | `COMMENT_CACHE_PROJECT_SETTINGS_TTL_SECONDS`, 180 s | `project-settings` | none | live |

Tag key template: `comment:<env>:<project_id>:cache-tag:<kind>:<tag_id>:v1`, TTL `CACHE_TAGS_TAG_TTL_SECONDS`, 600 s.

| `<kind>` | Names | Flushed after the commit of |
|---|---|---|
| `public-list` (by digest) | The root comments of one root type on one target: lineage, story, commentable type and id | A change to a comment that was publicly visible, for its old and new lists; for a reply, the lists of both root types |
| `thread-replies` | The replies under one comment, by its public id | A new visible reply, and a change to a comment that is or was publicly visible, for its parent and its thread root |
| `note-owner` (by digest) | The private notes of one user | Each write to a note of that user |
| `viewer-reactions` (by digest) | One user's reactions on one target | That user's reaction change on that target |
| `queue-status` (by digest) | The queue of one comment status | A new `pending_review` comment; each change to a non-private comment, for its old and new status |
| `moderation-comment` | One comment, by its public id | Each change to that non-private comment; a new or closed flag on it |
| `moderation-history` | The audit trail of one comment, by its public id | Each audited write on that comment |
| `moderation-flags`, `<tag_id>` `all` | Every flag of the project | A change of the status of a flag (a new flag waits); a change of status, deletion or a shown field of a non-private comment |
| `target-closure` (by digest) | The closure state of one target | Closing or reopening the target |
| `moderator-roster`, `<tag_id>` `all` | The moderators of the project | Each roster change |
| `project-settings`, `<tag_id>` `all` | The comment settings of the project | Each settings change |

### Effective prefix per Laravel service

Laravel writes `<REDIS_PREFIX><cache prefix><key>` with no separator added (`RedisStore::setPrefix`). Target
for every row: the cache store on database 0 with an effective prefix of `<app>:<env>:`; other concerns on
their own logical database or instance.

| Service | Cache DB default | `REDIS_PREFIX` | Cache prefix | Prometheus storage prefix |
|---|---|---|---|---|
| `auth` | 1 (`config/database.php`) | `auth_database_` (same file) | `auth_cache_` (`config/cache.php`); store `file` in `.env.example` | `prometheus_auth_`, DB 1 (`config/observability.php`) |
| `content` | 1 (`config/database.php:194`) | `content_` (`.env.example`) | `content` (`.env.example`) | `PROMETHEUS_content_` (`config/observability.php`) |
| `comment` | 1 (`config/database.php`); the answer caches use connection `cache-tags`, database 0, prefix `comment:<env>:` | `comment_` (`.env.example`) | `comment` (`.env.example`); empty on store `cache-tags` (`config/cache.php`) | `comment_prometheus_` (`config/observability.php:66`) |
| `notification` | 1 (`config/database.php:178`) | `notification-database-` (`.env.example:64`) | `notification-cache-` (`.env.example:38`) | `<service_name>:prometheus:` (`config/observability.php:56`) |
| `vod` | not read | empty (`.env.example:62`) | `vod_cache` (`.env.example:55`); sessions on Redis (`:49`) | `vod_prometheus_` (`config/observability.php:36`) |
| `assessment-service` | 1 (`config/database.php:100`) | `assessment-service-database-` (`:79`) | store `array` (`.env.example:23`) | not read |

### Key templates

Every registered key that is not in *Cached answers* above. The keys of `entitlement-api` are all in that section, and so
are the answer caches of `comment`.

| Current template | Source | Purpose | TTL | Invalidation | Status and target |
|---|---|---|---|---|---|
| `wa-api:<env>:<project_id>:reports:<route>:<sha256>:v1` | wa `wa-api/internal/infrastructure/httpapi/reportcache.go` | One authorized `/api/v1/reports` answer for a preset period or for today; `<sha256>` covers the caller's scopes and every answer-changing input. Member routes, custom periods and failed, degraded or timed-out answers are never stored. `<app>` is `wa-api`, the workload, although the service is `wa` | `WA_API_REPORT_CACHE_TTL_PRESETS` (default 60 m) for the 7, 30 and 90 day presets; `WA_API_REPORT_CACHE_TTL_TODAY` (default 60 s); each within 1 s to 24 h or boot fails | TTL only | live |
| `news:corpus:v2:<project_id>:<corpus_version>` | news `internal/infrastructure/rediscache/corpus.go:183-184` | Published corpus | `NEWS_CORPUS_CACHE_TTL`, default 15 s (`corpus.go:69-70`) | Version shard bump | gap: `news:<env>:<project_id>:corpus:<corpus_version>:v2` |
| `news:corpus:s<shard>:version` | news `internal/application/port/ports.go:51-60` | Corpus version counter, 16 shards | none: persistent by kit design | `INCR` post-commit on every write | gap: no TTL; target `news:<env>:corpus:s<shard>:version` (the kit requires the `:version` suffix, alaa-go-chi `rediskit/invalidator.go:23`) |
| `news:unread:<project_id>:<user_id>` | news `internal/application/port/ports.go:22-27` | Viewer unread count | 30 s | Deleted on the viewer's read (`command/view.go:64`) | gap: `news:<env>:<project_id>:unread:<user_id>:v1` |
| `verify-sms-<project_int>:<mobile>` for the login purpose and `verify-sms-<purpose>:<project_int>:<mobile>` for every other purpose; siblings `<key>:generation`, `<key>:failures` and `<key>:national_code` | auth `app/Services/Auth/OtpKeyspace.php` (prefix `auth.tokens.otp_cache_prefix`; connection `auth.tokens.otp_redis_connection`); `app/Services/Auth/OtpBoundNationalCode.php` | OTP code (the bare code, kept readable by the previous release during a rolling deploy), the generation that identifies the challenge for its SMS delivery, the wrong-guess counter, and the national code bound to the challenge | `otp_ttl_seconds`, default 120 s, minimum 10 (`OtpKeyspace::ttlSeconds`); the siblings share it | `app/Services/Auth/OtpService.php` `forget()`; `discard()` only while the generation still matches | gap: mobile in clear, integer project id; target `auth:<env>:<project_id>:otp-code:<mobile_digest>:v1` and one such key per sibling |
| `auth:otp:proof:<sha256(token)>` | auth `app/Services/Auth/OtpKeyspace.php` (`proofKey`), same connection | Single-use OTP proof issued for a non-login purpose; the key holds the token hash, never the token | `AUTH_OTP_PROOF_TTL_SECONDS`, default 600 s, minimum 10 | Consumed on use; TTL | gap: no `<env>`; target `auth:<env>:otp-proof:<token_digest>:v1` |
| `auth:sms:v1:{magfa}:rate:<unix_second>` | auth `app/Services/Messaging/Sms/SmsLimiterScripts.php` (derived inside the admission script from the declared `{magfa}:rate` base); prefix `SMS_REDIS_KEY_PREFIX` | Per-second provider request counter of the Magfa account | 2 s (`PEXPIRE` in the script) | TTL | gap: no `<env>`; the `{magfa}` account hash tag is the owner-approved exception in `Fleet bindings of the shape`, because the script derives this key and must stay in one Cluster slot; Bale's keys are the same with `{bale}`; `33-outbound-messaging-provider-contract.md` owns the semantics |
| `auth:sms:v1:{magfa}:inflight` | same script | Sorted set of in-flight capacity leases (account concurrency) | Lease: the adapter's call bound plus 5 s; the set expires one second after its newest lease | `ZREM` on release, `ZREMRANGEBYSCORE` of expired leases | gap, as above |
| `auth:sms:v1:{magfa}:aimd` | same script; `app/Services/Messaging/Sms/RedisSmsAccountLimiter.php` | AIMD state of the account: `rate`, `anchor_ms`, `last_cut_ms` | Refreshed on every write; long enough to climb from the floor back to the ceiling | TTL; a missing hash means the ceiling | gap, as above |
| `auth:sms:v1:{magfa}:cooldown` | `SmsLimiterScripts.php` (the THROTTLE script writes it); read by `RedisSmsAccountLimiter.php` | Account-wide pause set by a throttle that carried a readable `Retry-After` hint (Magfa and Bale HTTP 429, Bale body code 3); admission defers while it runs | The hint, clamped to `SMS_RETRY_AFTER_MAX_SECONDS` (default 60, read clamped to 1..3600) (`SmsRetryTiming.php`). Extend-only: `PSETEX` when the key is absent or has less time left, never shortened; a key without expiry is left alone | TTL, or an operator `DEL` | gap, as above |
| `auth:sms:v1:{magfa}:breaker` | `RedisSmsAccountLimiter.php` | Account breaker (account-class answers, operator) | `SMS_MAGFA_BREAKER_OPEN_SECONDS`, default 300 s | TTL, or an operator `DEL` | gap, as above |
| `auth:sms:v1:{magfa}:line:<line>:breaker` | `RedisSmsAccountLimiter.php` | One sender line's breaker (Magfa 20 and 34) | `SMS_MAGFA_BREAKER_OPEN_SECONDS`, default 300 s | TTL, or an operator `DEL` | gap, as above |
| `auth:sms:v1:{bale}:lane:bulk:breaker` | `RedisSmsAccountLimiter.php`, opened by `SmsProviderAdmission::openBreaker` | Bale campaign lane breaker: Safir 20/21 on campaign traffic stops Bale campaign batches only | `SMS_MAGFA_BREAKER_OPEN_SECONDS`, default 300 s | TTL, or an operator `DEL` | gap, as above |
| `auth:sms:v1:{magfa}:degraded` | `RedisSmsAccountLimiter.php`, written by a worker's transport breaker | Advisory: at least one worker sees the provider as unreachable; nothing reads it to decide | The breaker's open period | TTL | gap, as above |
| `auth:sms:v1:{all}:pause` | `RedisSmsAccountLimiter.php`; written by an operator (`auth` `docs/ops/sms-magfa-cutover.md`, Pause and rollback) | Operator pause of every provider | The expiry the operator sets; without one it holds until deleted | Operator `DEL` or TTL | gap: no `<env>`; `{all}` hash tag, though no multi-key operation touches it with another key (it is read alone) |
| `auth:sms:v1:bale:not_user:<hmac>` (`<hmac>` is HMAC-SHA256 of `<project id>:<canonical mobile>` under a key the service derives from its application key) | auth `app/Services/Messaging/Sms/RedisNotBaleUserMemo.php` | Memo that a recipient has no Bale account; the Bale lane skips that recipient. The key holds a keyed digest, never the number; a Redis failure is logged and reads as not remembered | 7 days (`TTL_SECONDS`, owner decision 2026-10-20) | TTL | gap: no `<env>`, as the other `auth:sms:v1:` keys |
| `auth:sensitive-attempts:v1:` + `auth:otp:request:<purpose>:<project_int>:<mobile_fp16>`, `auth:otp:verify:<purpose>:<project_int>:<mobile_fp16>`, `auth:otp:sms:<mobile_fp16>`, `auth:refresh:<token_fp16>` (`<..._fp16>` is the first 16 hex characters of the unkeyed SHA-256 of the canonical mobile or of the refresh token) | auth `app/Support/Auth/OtpRateLimitKeys.php`; `app/Services/Auth/RedisAuthAttemptLimiter.php` (prefix `auth.tokens.sensitive_attempt_limiter_prefix`); `app/Http/Controllers/Api/Auth/AuthController.php` | OTP-request, OTP-verify, per-mobile SMS and refresh attempt limiters. No key holds the client IP | Window and limit defaults: request and verify 5 per 300 s, SMS per mobile 8 per 600 s, refresh 10 per 60 s (`config/auth.php`) | Window expiry; release by owner | gap: no `<env>`; integer project id; unkeyed truncated digest of a mobile number or token (target: a keyed digest); a limiter belongs off the cache database |
| `auth:totp:step-up:<user_id>:<project_int>:<purpose>` | auth `app/Support/Auth/TotpStepUpProofStore.php` (prefix `AUTH_TOTP_STEP_UP_CACHE_PREFIX`, `config/auth.php`) | Local step-up proof that `require_totp` reads; the value is the id of the credential that issued it | `AUTH_TOTP_STEP_UP_TTL_SECONDS`, default 300 s, minimum 30 (`config/auth.php`; `app/Services/Security/TotpStepUpService.php`) | TTL, or `forgetAllForUser` after a disable or reset (`TotpService.php`; `TotpResetService.php`) | gap: integer project id; target `auth:<env>:<project_id>:totp-step-up:<user_id>:<purpose>:v1` |
| `auth:totp:step-up:proof:<jti>` | `TotpStepUpProofStore.php` | Binds a gateway proof token (`<jti>`, a random lowercase UUID, which the gateway injects as `X-TOTP-PROOF-ID`) to the credential that issued it; the value is the credential id; written only when proof-token issuance is on | The proof's expiry, as above | TTL, or `forgetAllForUser` | gap: no `<env>`; target `auth:<env>:totp-step-up-proof:<jti>:v1` |
| `auth:totp:step-up-index:<user_id>` | `TotpStepUpProofStore.php` | The user's list of the two proof key kinds above, so a disable or reset forgets all of them in every project and purpose | The newest proof's expiry, refreshed by each issue | `forgetAllForUser` removes it with the keys it lists; otherwise TTL | gap: no `<env>`; raw numeric user id (see Open decisions); target `auth:<env>:totp-step-up-index:<user_id>:v1` |
| `auth:totp:attempts:quota:enroll:<user_id>`, `auth:totp:attempts:quota:admin_reset:<user_id>` (`<user_id>` of the admin for the reset) | auth `app/Support/Auth/TotpAttemptLimiter.php` (`quotaKey`; prefix `AUTH_TOTP_ATTEMPT_RATE_LIMIT_PREFIX`, `config/auth.php`) | Hourly quota of enrolment calls (all outcomes) and of admin TOTP reset calls, counted by Laravel `RateLimiter` with its `:timer` sibling | 3600 s window; limit `AUTH_TOTP_ENROLL_MAX_PER_HOUR` default 5 (clamped 1..100) and `AUTH_TOTP_ADMIN_RESET_MAX_PER_HOUR` default 10 (clamped 1..1000) | Window expiry | gap: no `<env>`; raw numeric user id; a limiter belongs off the cache database; target `auth:<env>:totp-quota:<action>:<user_id>:v1` |
| `auth:totp:attempts:<project_int>:<user_id>:<action>:<sha256_16>` (`<sha256_16>` is the first 16 hex characters of the client IP's SHA-256) and `auth:totp:attempts:user:<bucket>:<user_id>` | `TotpAttemptLimiter.php` (`key`, `userKey`) | Failed TOTP attempt limiters: one per user, action and client address, one per user across addresses | `AUTH_TOTP_ATTEMPT_RATE_LIMIT_DECAY_SECONDS`, default 300 s; limits `AUTH_TOTP_ATTEMPT_RATE_LIMIT_MAX_ATTEMPTS`, default 5, and `AUTH_TOTP_ATTEMPT_RATE_LIMIT_MAX_ATTEMPTS_PER_USER`, default 10 (`config/auth.php`) | Window expiry; cleared on success | gap: no `<env>`; unkeyed truncated IP hash, against the 2026-11-12 no-IP-rate-limit decision (`22-failure-load-and-deprecation-contract.md`); raw numeric user id; a limiter belongs off the cache database |
| `auth:<env>:profile-catalogs:v3`; `auth:<env>:profile-catalogs:tagged:v1:snapshot` and `...:tagged:v1:generation` | auth `app/Providers/AppServiceProvider.php`; `app/Repositories/Profile/ProfileCatalogRedisTransport.php` | Profile catalog lists; the tagged pair is a snapshot fenced by a generation | `cache.profile_catalog_ttl_seconds`; the generation key 86400 s | TTL; a generation change makes the snapshot unreachable | live shape; global by design (no tenant segment) |
| `auth:<env>:registration-policy:v1:<project_int>` | auth `app/Repositories/Registration/CachedProjectRegistrationPolicyRepository.php` | One project's registration policy | `AUTH_REGISTRATION_POLICY_CACHE_TTL_SECONDS`, default 600 s | Dropped on a policy write; TTL bounds a failed drop | gap: integer project id and version before the id; target `auth:<env>:<project_id>:registration-policy:v1` |
| `available-bank-gateway-urls` | auth `app/Helpers/helpers.php` | Gateway list | `CACHE_1`, default 0 (`config/constants.php`) | TTL | gap: `auth:<env>:bank-gateway-urls:v1` |
| `sms:rate:bucket:mediana`, `sms:rate:override:mediana` | auth `app/Services/SmsRateLimiter.php` | Legacy Mediana token bucket and its operator override | Bucket 120 s; override not read | TTL | gap: no `<app>`, no `<env>`; target `auth:<env>:sms-rate:mediana:v1`, off the cache database |
| `content:<env>:<project_id>:course-summary-page:first:v1` | content `app/Support/Content/Cache/RedisCourseSummaryCache.php` | PostgreSQL generation fingerprint and up to 100 viewer-neutral course summaries | `CONTENT_COURSE_SUMMARY_CACHE_TTL_SECONDS`: 1..300 s, default 30 s. The contract allows up to one hour for this cache, because every read verifies the generation and every write that affects the summary changes it | Transactional PostgreSQL generation change invalidates the entry immediately. Old values expire by TTL. | live (opt-in, cache database 0) |
| `<REDIS_PREFIX><cache prefix>illuminate:foundation:down` (cache prefix `content-service` by default in `config/cache.php`, `content` in `.env.example`) | content `config/app.php` (`maintenance`: `APP_MAINTENANCE_DRIVER=cache`, `APP_MAINTENANCE_STORE=redis` in `deploy/service.yaml`); laravel/framework `CacheBasedMaintenanceMode` (v13.46.0); read at content `main` `ea96b89` on 2026-12-15 | Laravel maintenance flag shared by every replica | none: `put` without a TTL | Deleted by `php artisan up` | gap: no TTL and no `<app>:<env>:` prefix; on the cache connection, database 1 (`REDIS_CACHE_DB`) |
| `content:rating-aggregation:active` | content `app/Support/Content/Ratings/RatingAggregationDispatcher.php:35` | Aggregation lease | `ratings.aggregation.lease_seconds`, default 120 s (`:105-108`) | Owner forgets it (`:100-101`) | gap: `content:<env>:rating-aggregation-lease:v1`, off the cache database (a lock) |
| `<REDIS_PREFIX><cache prefix>illuminate:foundation:down` (cache prefix `comment-service` by default in `config/cache.php`, `comment` in `.env.example`) | comment-service `config/app.php` (`maintenance`: `APP_MAINTENANCE_DRIVER=cache`, `APP_MAINTENANCE_STORE=redis` in `deploy/service.yaml`); laravel/framework `CacheBasedMaintenanceMode` (v13.46.0); read at comment-service `main` `a4eece4` on 2026-12-15 | Laravel maintenance flag shared by every replica. `app/Http/Middleware/FailOpenMaintenanceCheck.php` reads it on every route and serves the request when Redis cannot be read; a readable flag still answers 503 | none: `put` without a TTL | Deleted by `php artisan up` | gap: no TTL and no `<app>:<env>:` prefix; on the cache connection, database 1 (`REDIS_CACHE_DB`) |
| `show:lang:<locale>:id:<user_id>`, tag `users` | notification `app/Models/Base/BaseModel.php:55`; `app/Repositories/Base/BaseCacheRepository.php:21-27` | User by id | 86400 s (`BaseModel.php:35`) | Tag flush on write (`app/Services/User/UserService.php:37,43,58`) | gap: `notification:<env>:user:<user_id>:<locale>:v1` |
| Laravel named limiters `md5(<name><by>)` plus `:timer` | content `AppServiceProvider.php:129-137`; comment-service `app/Providers/AppServiceProvider.php` (`commenting`, `api`) | API and commenting rate limits | Limiter window, 60 s | Window expiry | gap: prefix `<app>:<env>:` and off the cache database; the hashed part is framework-generated |
| Not enumerated | vod `app/`; auth `app/Classes/EloquentBuilderWithCache.php` | Legacy `Cache::` call sites and model-binding cache | `CACHE_*` constants | Not inventoried | gap: inventory owed by each owner |
| `authz-sidecar:<env>:<project_id>:decision:<store_id>:<model_id>:<cmode>:<kid>:<canon_hmac>:v1` (no generation or evidence-digest segment: a new projection generation is a new store, so a new keyspace; `<cmode>` is `m` for `MINIMIZE_LATENCY` or `h` for `HIGHER_CONSISTENCY`; `<canon_hmac>` is `HMAC(K_key, ...)` over project, subject, relation, object, location digest and the catalog hierarchy; `<kid>` is the lowercase hex of the first 8 bytes of `HMAC-SHA256(K_mac, "kid")`, so a new `K_mac` is a new keyspace; authz-sidecar `c7f5286`) | `authz-sidecar: internal/decisioncache/keys.go`, `docs/deny-v2-checker.md` (*Time, keys and entries*); RFC 0007 §5 still shows the earlier template | Whole authorization decision | Allow 15 m, deny 15 s; bundle maxima 30 m, 45 s | Token rotation, then TTL | live (mode `redis` only; cache database 0) |
| `authz-sidecar:<env>:<project_id>:project-token:v1` | RFC 0007 §5; `keys.go` | Project clear token (random 128-bit) | Created with a short TTL (the write-back cutoff `Q + E + skew` rounded up to 15 s); an entry write extends it to 60 m (`2 * hard_ceiling_ms`) (`authz-sidecar: internal/decisioncache/cache.go:46-56`) | Rotated by a project clear | live |
| `authz-sidecar:<env>:<project_id>:subject-token:<subject_hmac>:v1` | RFC 0007 §5; `keys.go` | Subject-in-project clear token | as the project token | Rotated by a subject clear | live |
| `authz-sidecar:<env>:global-token:v1` | RFC 0007 §5; `keys.go` | Global epoch token (no global clear: the user accepted "no cross-project clear") | 60 m | Rotated by a replica that finds the redis-mode lease absent (an off period, a full restart or a lapsed lease), not by a clear (`internal/decisioncache/cache.go:20-33,538-579`) | live |
| `authz-sidecar:<env>:redis-mode-lease:v1` | `authz-sidecar: internal/decisioncache/keys.go`; `cache.go:20-33,507-530` | Marker that a redis-mode replica ran; an absent marker triggers the global-token rotation | 30 s, refreshed every 10 s | TTL | live (cache database 0) |
| `authz-sidecar:<env>:<project_id>:clear-cooldown:project:v1`, `authz-sidecar:<env>:<project_id>:clear-cooldown:<scope>:<subject_hmac>:v1` (`<scope>` is `subject` or `decision`) | RFC 0007 §6.6 `:243`; `authz-sidecar: internal/decisioncache/keys.go`; `clear.go:53-54,187-212` | Project or subject clear cooldown (a limiter: limiter database, not the cache database; RFC 0007 §8 Eviction), `SET NX PX`; unlinked early when a clear is shed | 60 s project, 5 s subject and decision | TTL, or early release | live (limiter database `AUTHZ_SIDECAR_DECISION_CACHE_REDIS_LIMITER_DB`, default 1, never 0: `internal/config/decision_cache_clear.go:28-29,72`; `redis.go:71-79`) |

Services with no Redis key found: `entitlement-spoa`, `gateway`, `notif`,
`tusd`. `ticket` has an emptied working tree at `dfbe181` ("remove all to migrate to golang ticket service").

The `wa-api` report cache has one switch: `WA_API_REPORT_CACHE=false` turns it off while `REDIS_URL` stays set,
and a blank `REDIS_URL` also keeps it off. While the cache is off `wa-api` forces `WA_API_REPORT_SNAPSHOTS` off at
boot. A Redis failure never fails a read: `wa-api` computes the answer.

## Owner decisions

Register `292b831` (`entitlement-api: docs/decisions/mesh-145d79be-decision-register.md`), owner, 2026-10-10:

- **D-CA-12, Redis AUTH is selected by env in every environment.** The Redis a service is given may or may
  not require AUTH, locally and in production alike, and the choice never depends on `APP_ENV`. With AUTH the
  service uses its own ACL user (`~<app>:*`); the ACL user applies only when the Redis requires AUTH. Without
  AUTH no credentials are sent. An unauthenticated connection is not reported in logs or readiness.
  Cache safety does not depend on AUTH, because every `authz-sidecar` value is MAC-authenticated.
- **D-CA-13, break-glass flush by tag.** A tag is the service name plus the tenant (`project_id`); flushing a
  tag invalidates every entry under it. In `authz-sidecar` the per-project token is the (service, tenant) tag,
  so a tenant flush is the existing project-scope clear. The global token is the whole-service tag, and a
  whole-service flush is an operator runbook action that rotates it. The clear API has no global scope. This
  operator tag is not a key of section *Cache tag keys*.

## Open decisions

- Persistent keys (rediskit version counters, promphp metric storage) contradict the explicit-TTL rule.
- Whether a numeric `user_id` or a raw IP address is PII in a key is unresolved outside cache tags; RFC 0007
  Section 5 and section *Cache tag keys* keep the user inside an HMAC.
- Redis topology: one shared instance today. If a cluster is adopted, a service needing multi-key reads raises a
  co-location request here; RFC 0007 reads switch to pipelined GETs, and the one-`MGET`
  read of an entry with its cache tags needs a reviewed replacement. Until then no `{}` hash tag is allowed beyond the
  exception in `Fleet bindings of the shape`.
- Deploy creates one ACL user with a `~<app>:*` pattern so far: `wa_api` on `~wa-api:*`, limited to `GET`, `SET`,
  `EXPIRE` and `PING` (`deploy: docker-compose-dev-only-infra.yaml`, enabled by `WA_REDIS_PASSWORD`). Every other
  service still connects with the shared credentials.
