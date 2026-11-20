# End-To-End Flow And Boundaries

Use this file when the task is about how the Ala platform fits together end-to-end, especially for onboarding an agent or a frontend developer to the shared system shape.

## High-level system view

The Ala platform is organized in layers with clear ownership:
- client applications send public traffic to the gateway
- the gateway is the external trust boundary
- the gateway verifies access tokens, removes untrusted internal headers, injects trusted identity and project context, and forwards requests to the right backend. Before you decide whether a route requires a bearer, or what a public path does with a present, absent or failing one, read `alaa-trust-gateway-auth references/10-verification-and-ingress.md` ("Verification order on a protected route", "A public path takes an optional bearer").
- when a route family needs fine-grained request-time authorization, the gateway calls `authz-sidecar` or `entitlement-spoa`
- backend services own their business domains and internal logic
- `entitlement-api` keeps business truth; the `reflector` role inside `entitlement-api` writes derived tuples (`entitlement-projector` is retired); `authz-sidecar` checks OpenFGA under the `authz-openfga` model contract; the steps are under "Authorization mesh flow" below

Rules:
- do not let services recreate browser-facing trust assumptions on internal hops
- the gateway is the only component that verifies an end-user access token. `auth` issues tokens, the
  gateway verifies them, and every other service consumes the trusted headers the gateway projects. No
  other service parses, validates, introspects, or refreshes a bearer token, and no other service reads
  `Authorization` on a product route, because a second verifier drifts from the gateway's answer on
  algorithm, clock skew, issuer, audience, and revocation, and the two then disagree during exactly the
  incident that needs one answer. Observable: in a backend repository, a search for `Authorization`,
  `Bearer`, or the JWT library name returns no read on a product route; an outbound `Authorization` header
  carrying a service credential to a dependency such as OpenFGA is not an end-user token and is out of
  scope for this rule.
- keep route ownership clear so frontend, gateway, and backend work stay aligned
- prefer direct ownership boundaries over convenience coupling across service internals
- backend services may keep local user projections or immutable request snapshots, but `auth` remains the source of truth for current identity state

## Current services and responsibilities

### Existing services

- `auth`
  - canonical auth and profile source of truth for sign-in, tokens, sessions, profile truth, and trusted identity APIs
- `content`
  - new macroservice for `course`, `set`, and `content`
- `vod`
  - legacy learning and playback service during migration; on the deprecation path for learning-content ownership
- `comment`
  - discussion service for comments, replies, likes, moderation, and related activity
- `ticket`
  - support service for ticket creation, replies, assignment, status changes, and follow-up flows
- `wa`
  - watch and analytics service with two workloads: Vector ingestion of client events and of producer facts into
    ClickHouse, and `wa-api`, a Go read service behind the gateway (route `wa-api`, public prefix `/wa/api`) that
    serves the reports from ClickHouse
- `entitlement-api`
  - normalized authorization business truth; its in-service `reflector` role is the derived tuple writer into OpenFGA (the `entitlement-projector` service is retired)
- `authz-openfga`
  - canonical model/contracts and derived OpenFGA graph for fast checks
- `authz-sidecar`
  - request-time checker for the gateway

### Components being evaluated

These are not yet stable ownership surfaces. Each must satisfy every surface this skill defines that it
actually exposes: envelopes, headers, event and code names, readiness shape, metric names, and the failure
and load contract. Being under evaluation does not exempt a component from a surface it exposes.
- `notification-core`
- `realtime-hub`
- delivery workers
- queue or broker backbones such as RabbitMQ or Redis Streams

## Baseline platform flow

Treat the default Ala flow like this:
- public client or frontend -> gateway -> backend service
- gateway -> request-time authorization runtime such as `authz-sidecar` or `entitlement-spoa` when the route family uses fine-grained authorization
- backend service -> backend service only for internal workloads that truly require a synchronous hop
- backend service -> async infrastructure for queue, event, or job delivery when appropriate
- normalized business change -> `entitlement-api` (relay, then its `reflector` role) -> OpenFGA for derived fine-grained authorization state, as rule projection tasks on `projector.commands` with the outcome recorded in the service's own database and no receipt (see "Authorization mesh flow")

## Simple user journey

In a normal user journey:
- a learner calls a gateway-facing route
- if the route is protected, the gateway verifies the token, strips spoofed internal headers, injects trusted context such as `X-User-Id` and `X-Project-Id`, and decides whether request-time authorization is also required
- sign-in and token refresh flows reach `auth`
- every new learning-content integration targets `content`; only traffic already migrating may still pass through `vod`, and no new integration is built against `vod`
- discussion actions reach `comment`
- support actions reach `ticket`
- watch or telemetry ingestion reaches `wa`
- protected route families that use fine-grained authorization are checked first by `authz-sidecar` or `entitlement-spoa`, using the derived authorization state stored in OpenFGA

From the user point of view, this feels like one product. Inside the platform, each layer keeps a clear responsibility.

## Media timeline unit contract

This contract applies only to media playback positions, media durations, timepoints, and watch analytics. It does not redefine ISO-8601 timestamps, database `created_at`/`updated_at` fields, log fields, metric suffixes, or timeout configuration.

- `content` owns editorial and product playback time in whole seconds: `time_seconds`, `duration_seconds`, `estimated_duration_seconds`, and `last_position_seconds`.
- The client sends and consumes video-linked `comment.timestamp` values in whole seconds. `comment-service` persists the integer unchanged; it must not silently convert the client contract.
- `wa` owns analytics event times and watch-segment positions in whole milliseconds, using fields explicitly suffixed `_ms`, including `event_ts_ms`, `start_pos_ms`, `segment_from_ms`, `segment_to_ms`, and `segment_watched_wall_ms`.
- At the client-to-WA boundary, convert seconds to milliseconds exactly once (`seconds * 1000`). When WA analytics is used to position a content timepoint or a comment/note, convert milliseconds to seconds exactly once (`milliseconds / 1000`) and apply the receiving field's documented integer/rounding policy.
- Do not infer a unit from a bare field name. New cross-service media timeline fields must use an explicit `_seconds` or `_ms` suffix. A pre-existing bare field keeps its owning client/service contract and must be documented at the integration boundary.

## How entitlement repositories fit into the Ala stack

- the gateway owns authentication
- `authz-sidecar` owns request-time checks; `entitlement-spoa` is a future adapter
- `entitlement-api` owns normalized authorization business truth and, in its `reflector` role, writes the derived tuples (`entitlement-projector` is retired)
- `authz-openfga` owns model/contracts; OpenFGA stores derived effective authorization state

For a normal backend behind gateway, the practical rule is:
- trust the gateway authentication result
- trust the gateway allow or deny result for the route
- normalize trusted identity context once near ingress
- still enforce business authorization, validation, and data-safety rules inside the backend

Do not make a normal backend behave like the gateway, the request-time checker, or the entitlement control plane unless the repository explicitly owns that role.

## Authorization mesh flow

Verified 2026-10-10 from each repository's `docs/handoffs/mesh-145d79be-registry-inventory.md`, which cites
every step at `file:line`. The write path was re-stated 2026-11-01 for the in-service `reflector` (D-AP-12, D-CT-6); the read path is unchanged. Names are registered in `23-queue-and-exchange-registry.md`.

First-party gRPC paths in this flow are historical implementation evidence. Activation is deferred under
the [current gRPC release policy](15-deployment-and-runtime-contract.md#grpc-in-the-current-development-release).

Write path:

| # | Owner | Input | Action | Output |
|---|---|---|---|---|
| 1 | `entitlement-api` api | admin grant or deny mutation (HTTP, with gRPC deferred) | commits the business revisions and, in the same transaction, rule heads, change sequence, intent manifest, and per-generation tasks; never publishes (`internal/projectionsource/doc.go:1-12`) | `projection_tasks` rows |
| 2 | `entitlement-api` projection-worker relay | due `projection_tasks` | publishes each task mandatory and confirmed, then claims it again after the fixed outcome timeout (`ENTITLEMENT_API_RELAY_OUTCOME_TIMEOUT`, audit reason `outcome_timeout`) or a lease expiry; there is no receipt and no backoff (D-CT-6) | `rule_projection.task.v1` on `projector.commands` |
| 3 | `entitlement-api` `reflector` role | task | takes the per-rule engine claim under the head lock (transaction 1), calls OpenFGA with no transaction open, using the store and model of the `projection_generations` row (D-AP-12) | OpenFGA tuples |
| 4 | `entitlement-api` `reflector` role | task outcome | records the outcome in `projection_task_outcomes` and releases the claim under the head lock (transaction 2), then acks the task; an exhausted attempt counter records `dead_lettered` (D-AP-12, D-AP-14) | outcome row |
| 5 | `entitlement-api` projection-worker | outcome row | blocks the rule on terminal failure, plans successor tasks, and the checkpoint advancer settles changes | settled tasks; successor `projection_tasks` |

Read path:

| # | Owner | Input | Action | Output |
|---|---|---|---|---|
| 0 | `authz-openfga`, `authz-sidecar` | operator-supplied generation; the sidecar's environment pins | `authz-openfga` `bootstrap` emits schema-2 runtime pins (store, model and generation among them; the generation is owned by `entitlement-api`) (`authz-openfga: scripts/openfga/delivery.py`). The sidecar reads `OPENFGA_STORE_ID`, `OPENFGA_AUTHORIZATION_MODEL_ID`, `OPENFGA_MODEL_LABEL` and `OPENFGA_MODEL_SHA256` from its environment; no operator evidence file is mounted. The `authz-admission` preflight takes no arguments and refuses the sidecar start unless those pins bind to the image-owned contract bundle, the engine serves the pinned model and the `ListObjects` probe passes. It attests neither store completeness nor remote engine settings (`authz-sidecar: docs/delivery.md`, `internal/admission/admission.go`) | admitted pins |
| 1 | gateway | protected request | sends `HEAD /internal/authz/check` with trusted headers (`authz-sidecar: internal/httpserver/server.go`) | check request |
| 2 | `authz-sidecar` | trusted headers | sheds with 503 `REQUEST_SHED` at the decision bound; checks safety, model fence, project, principal, location, endpoint category, target, and store and model pins, refusing with 400, 401, 403, or 503 before any OpenFGA call (`internal/decision/engine.go`, `Evaluate`) | refusal, or a check |
| 3 | `authz-sidecar` | pinned store and model | runs a read-only OpenFGA Check, or `ListObjects` plus `BatchCheck` for a location context, at the consistency `26-request-time-authorization-openfga/30-sidecar-and-openfga-check.md` states; never writes tuples (`internal/decision/engine.go`) | 204 allow or 403 deny with `X-Authz-Decision-Id`, `X-Authz-Decision-Code`, `X-Authz-Model-Id` |

Side flows:
- Expansion: `POST /api/v1/admin/expansions/object-access` queues a job; the `entitlement-api` expansion-worker consumes `notif.retrieve_users`, expands group principals through `notif.expand_users` (the historical gRPC path to `auth` is deferred), and publishes `notif.recipient_chunks` when the job carries a notification id (`entitlement-api: internal/workers/expansion_worker.go:94-135`).
- Deferred content sync: the historical gRPC `ContentSyncService` calls `source.Apply`, so content changes enter write-path step 1 (`entitlement-api: internal/contentsync/service.go:214,318,349`).
- The legacy `grant.*` and `deny.*` relay to `entitlement.projector.work` and the `entitlement.reconciliation` trigger are removed (AP-6 closed, D-AP-10); `entitlement.events` remains `gap`.

## Frontend and gateway orientation

Rules:
- frontend clients call documented gateway-facing routes, not service-local routes discovered from backend repos
- frontend clients must never generate or rely on a trusted internal header. `30-trusted-ingress-and-laravel-contract.md` owns the list, for example `X-Project-Id`, `X-User-Id`, `X-Access`, `X-Access-Token-Id`, `X-User-Roles`, `X-Admin-Scopes`, `X-User-Mobile`, `X-User-Fname`, `X-User-Lname`, `X-Location-*`, `X-TOKEN-*` and `X-USER-SCOPES`
- trusted headers belong to the gateway-to-service contract, not the public client contract
- if a route is operational, frontend clients must not treat it as product behavior
- if a route previously depended on the retired profile blob, move that client integration to the public auth or profile APIs instead of reviving `X-Profile`
- for auth terms acceptance and the retired `accept-terms` flow, read `05-scope-service-modes-and-auth-routing.md`, which owns the auth policy routing

Route-shape reminder:
- gateway-facing routes may include a service prefix such as `/auth`, `/content`, `/comment`, `/ticket`, `/vod`, `/wa`, or `/entitlement`
- the current default public gateway service-prefix map for frontend clients and framework-free SDKs is:
  - `auth` -> `/auth`
  - `content` -> `/content`
  - `comment` -> `/comment`
  - `tusd` -> `/tusd`
  - `wa` -> `/wa`
  - `entitlement` -> `/entitlement`
- WA route family (owner ruling 2026-11-14; gateway source at `4de96f3`, wa decision 35). All of WA sits under the one public prefix `/wa`. There is no `/wa-reports` prefix; a document or client that names one is drift to remove.
  - `POST /wa/ingest/v1/events`: public, exact path; goes to Vector, prefix not stripped. Read the wa-side status in `95-fleet-conformance.md` before you rely on the path. Before you decide what this path does with a present, absent or failing bearer, or with a guest batch, read `alaa-trust-gateway-auth references/10-verification-and-ingress.md` ("A public path takes an optional bearer", "WA ingest").
  - `GET /wa/api/v1/*`: bearer required, `401` without; goes to `wa-api`, service-local `/api/v1/*`.
  - `GET /wa/api/ready`: public, exact path; the gateway aliases it to Vector `/health` on `8687` (owner 2026-11-03, kept 2026-11-14; wa decision 41). On a `503` the gateway renders the static `SERVICE_NOT_READY` readiness envelope. A `200` passes Vector's health body, which is not the readiness envelope. Vector `/health` reflects process health, not ingest binding or sink delivery.
  - Ingest envelope project: `identity.project_id`, a lowercase canonical UUIDv7. The client sends it on every envelope, with a token or without one, because a dropped bearer turns the batch into a guest batch after the client sent it. The client never sends `X-Project-Id`. When WA reads it and how it treats a bad value are owned by `alaa-trust-gateway-auth references/10-verification-and-ingress.md` ("WA ingest").
- the client contract's `consumes.apiPrefixes` are exactly `/auth`, `/content`, `/comment`, `/tusd`, `/wa`, `/entitlement`; the gateway's `clientDelivery.apiPrefixes` mirrors that list
- `entitlement` is the `entitlement-api` admin/control-plane surface (a privileged admin/operator SDK such as `@alaa/sdk-entitlement`), not an anonymous end-user route family; the public prefix uses the short key `/entitlement`, never `/entitlement-api`, and the internal service name stays `entitlement-api`. As with every entry here, the gateway repo owns activation — verify the rendered HAProxy route table before relying on it.
- that first service prefix is a gateway routing prefix, not necessarily a backend route prefix and not necessarily the same concept as a child SDK `servicePrefix`, `apiPrefix`, or fixed ingest path
- clients and SDKs compose the public gateway path exactly once, through an existing public configuration seam such as a service base URL or a child route-prefix option, and must not change a child SDK or service route definition in order to satisfy gateway routing
- trusted internal routes stay service-owned and are not public frontend discovery surfaces
- operational routes remain separate from product routes even when they share the `/api/*` prefix
- service-local routes may differ after gateway prefix stripping
- when `stripPathPrefix: true`, the gateway routes on the public prefixed path, strips only the configured gateway prefix, and forwards the remaining backend-visible service-local path
- do not collapse or de-duplicate repeated path segments at runtime; if a duplicate segment appears, decide whether it is intentional public-vs-child route composition or a bad config, then fix the config seam rather than rewriting paths ad hoc
- for client SDK and frontend package work, do not change child SDK source or backend routes to add a gateway prefix; apply the prefix through public config instead, such as core `baseUrls`, child `servicePrefix` or `apiPrefix`, or a service-specific path option
- if a child path is fixed, as with WA ingest, apply the gateway prefix through the service base URL
- for aggregate SDKs such as `@alaa/sdk`, default `createAlaaSdk(config)`-style factories to the canonical prefix map, but never rewrite service roots supplied through an injected core; the core owner must provide gateway-compatible roots
- for the current frontend SDK set, auth is special: preserve the auth child route prefix that already includes its service route family and point the auth core base at the gateway root; apply content, comment, tusd, and WA gateway prefixes through shared core `baseUrls`
- do not pass child route-prefix overrides solely for gateway routing, and do not trim, rewrite, or de-duplicate repeated path segments between the gateway prefix and child-defined route path
- before claiming a prefix is active in an environment, verify the gateway route table and the rendered HAProxy config: in the `gateway` repository, read `charts/gateway/values*.yaml` and `docker/values.shared-network.yaml`, then the rendered `gateway.loadbalancer.yaml` or `gateway.ingress.yaml`. Resolve those paths against the local checkout of `gateway`; never hardcode an absolute machine path into this skill or into a service repository.
- use `/alaa-trust-gateway-auth` for exact trusted-ingress and prefix-strip behavior when the task depends on those details; use `/alaa-haproxy` when actual HAProxy routing, ACL order, or path rewriting is in scope

## Role snapshot propagation and provisional backend freeze

Auth issues the compact `rol` access-token claim as a deterministic JSON array of canonical role names. New and refreshed tokens include the claim even when the array is empty. Each role must match `^[a-z][a-z0-9_]{0,47}$`; the array must be bytewise sorted, duplicate-free, contain at most 16 roles, and serialize to at most 1024 bytes of compact JSON.

Gateway rules:
- delete every client-supplied `X-User-Roles` header on public and protected routes before routing
- after successful JWT verification, treat an absent `rol` as temporary compatibility with older tokens
- when `rol` is present, reject malformed JSON, a non-array value, non-string entries, invalid names, unsorted or duplicate values, more than 16 entries, or compact JSON larger than 1024 bytes before proxying
- inject only the normalized compact JSON array as trusted `X-User-Roles`

Downstream rules:
- user-role semantics are not finalized for backend decision-making; read `28-backend-permission-authorization-and-role-freeze.md`
- authorize with catalog-owned permission bits from trusted `X-Access`, plus the contract-defined OpenFGA decision where applicable
- do not add role-based authorization, access tiers, policy selection, data scopes, response shaping, routing, validation, or feature behavior
- a service that passively captures `X-User-Roles` must accept it only from the sanitized gateway path, validate the same bounds near ingress, and keep it distinct from `X-Access`
- roles may be retained only as non-authoritative observability or future-use metadata; their presence, absence, or freshness must not change request outcomes
- do not let a public client supply or override role context
- role changes take effect for new or refreshed access tokens; existing access tokens retain their issuance-time snapshot until refresh, expiry, or revocation
- do not activate role-based backend behavior until this skill explicitly records finalized role semantics and rollout rules

## Operational caller expectations

`10-core-service-contract.md` owns who may call `GET /api/health` and `GET /api/ready` and what a client
must not depend on them for. Read it there.

## Private and public identifier boundary

Rules:
- private database identifiers belong to the service that owns the database and may be used for local persistence, joins, query planning, deterministic ordering, and pagination
- signed opaque cursors may encode private identifiers when needed for stable pagination, but clients must not parse, construct, or depend on cursor contents
- public APIs, URLs, event contracts, SDKs, client-visible references, and cross-service object references expose the owning domain's public identifier, never its private database identifier
- another service must not require access to, or synchronous resolution of, an owning service's private identifier
- OpenFGA and other systems outside the owning database boundary use the canonical public identifier or the contract-defined reversible object identifier derived from it, because the request and authorization boundaries carry public object identity
- for grant discovery, internal ordering may use `updated_at DESC, grant_stream_id DESC`; the private `grant_stream_id` may appear only inside a signed opaque cursor, while response bodies and public references continue to use public identifiers

How to decide whether a field breaks the rule above: for every field in every Resource, DTO, serializer, and
event payload, if dropping the row's auto-increment `id` column would change that field's value, the field
carries a private identifier and is a violation. A field named `id` that returns a UUIDv7 `public_id` passes;
a field named `section_key`, `user_id`, `flagged_by`, or `resolved_by` that returns a table's integer key
fails, whatever it is named.

What an owner may do to an id after another service holds it, the registry of published ids, and each id's form in
a claim, a header and OpenFGA ("Identifier form per layer") are owned by `31-cross-service-identifier-stability.md`.

### Canonical user identity

Auth's existing `users.uuidv7` is the sole public and cross-service user identifier: a lowercase,
hyphenated UUIDv7 string. Auth's `users.id` remains private to Auth. Other services may retain private
numeric user-table keys and foreign keys when they map them explicitly to this UUID; this rule does not
require changing every local schema primary key. No other service creates a second public UUID for the same
Auth user, and possession of the UUID grants no authorization.

Use the same UUID in API responses and target-user paths, SDKs, events and queue payloads, gRPC, and
cross-service or shared-cache identity. OpenFGA user subjects use `user:<canonical UUIDv7>` consistently;
preserve all other object-id encodings. Public and cross-service user identity always remains this UUIDv7.
Only the owning service may map it to its private storage key inside that service boundary. There is no
numeric actor exception and no accept-both fallback in the target contract.

For Auth's bootstrap admin only, the source is `Auth <repo>/database/seeders/AuthAdminUserSeeder.php`
(`USER_UUIDV7`). A new seed or reseed converges `users.id=1` to that pinned UUID; it does not assume any
other seeded users, and other users retain their existing UUIDs. Downstream seed references use the Auth
UUID, never a matching local numeric key. The current conformance status and dated adoption evidence belong
in `95-fleet-conformance.md`; that snapshot is not proof that a consumer has migrated.

This identity shape is a target contract, not evidence of runtime adoption. For token/header mechanics see
`/alaa-trust-gateway-auth`; for the narrowly dated first-release compatibility exception and its limits see
`22-failure-load-and-deprecation-contract.md`. Explicit plan-only or read-only requests remain read-only.

### Canonical `project_id` form

`project_id` is a canonical UUIDv7 string on every surface where that field name appears. There is no
exception.

The four surfaces, named because each one has been got wrong somewhere in the fleet:
- **HTTP payload** — request bodies, query parameters, DTOs, Resources, and serializers, inbound and
  outbound.
- **Event envelope** — the `project_id` field of the domain event envelope in
  `20-operational-and-observability-contract.md`, and of any command that carries one.
- **Log field** — the `project_id` structured log field in the same file.
- **Cache key** — every cache, lock, and rate-limit key whose scope is a project.

A service may still store, join, and index on an internal numeric project key. What it may not do is spell
that integer `project_id` on any of the four surfaces above. The reason differs per surface and all four
matter: a consumer in another service holds no mapping from `42` to a project and cannot recover the scope
of a fact; an operator correlating a log line to an event cannot join two different spellings of one tenant;
and a cache key built from the storage id cannot be invalidated by any component that holds only the public
identifier, so two services caching one tenant's data build two key spaces that never invalidate each other.

A producer enforces this at the envelope, not by convention: `auth` builds `project_id` from the project's
public id and refuses to publish an event whose project does not resolve to a UUIDv7
(`auth: app/Support/Messaging/PublicEventEnvelopeValidator.php`, `app/Services/Messaging/OutboxService.php`).

When no mapped row exists for an internal project id, the service omits the field entirely and emits
`input.validation.failed` with a stable validation code naming the unmapped id. It must not emit `null` as
if the project were absent, must not fall back to the internal numeric id, and must not invent a placeholder
UUID. An unmapped id is a data defect in the project registry, and substituting a value moves the defect
into every downstream consumer.

Observable that decides compliance: every Resource, serializer, outbox builder, event builder, log-context
builder, and cache-key builder that writes `project_id` writes the UUIDv7 string, never the column a foreign
key references. Search the repository for `project_id` and check the type at each write site; an integer at
any of them fails.

Laravel-specific validation, the registry lookup, and the resolve-in / resolve-out helper names are owned by
`30-trusted-ingress-and-laravel-contract.md`.

## List pagination contract

This file owns the **wire shape**: which parameters a list route accepts, which keys its response carries,
and which keys it must not. It does not own the **design method** — how to derive an ordering tuple whose
final component is unique, which composite index serves it, how the continuation predicate is written, what
the signed cursor carries, and how nullable sort columns, mutable sort values, and backward traversal are
handled. Those belong to `/alaa-keyset-pagination`. Read it before writing or reviewing a paginated query; read this
section for the keys that cross the wire.

Every list route on every Ala service paginates by keyset cursor. Offset pagination is forbidden on any list
a client can page through, except under the admin-table exception stated below, because an offset page
silently repeats or skips rows when a row is inserted or deleted between two requests, and because deep
`OFFSET` makes the database read and discard every skipped row on every page.

Request rules:
- The cursor parameter is `cursor`. Its value is the opaque string the previous response returned, and the
  client sends it back unchanged. An absent cursor requests the first page.
- The page-size parameter is `limit`, a positive integer, with a maximum the route documents; shared
  defaults and measured exceptions are owned by `22-failure-load-and-deprecation-contract.md`, `List page-size values`.
- A `limit` above the documented maximum is rejected with `400` and code `INPUT_VALIDATION_FAILED`. It is
  not silently clamped, because a client that asked for 500 and received 100 cannot tell it received a
  partial answer.
- Any out-of-range `limit` or `sort` outside the documented allowlist uses that same `400` input-validation code.
- `page`, `per_page`, `offset`, `skip`, `after`, and `before` are not accepted parameters. A service that accepts one today
  removes it through the deprecation procedure in `22-failure-load-and-deprecation-contract.md`.

Response rules:
- A collection response body carries `data` as an array, `meta.next_cursor`, and `meta.prev_cursor`.
- Do not add a sibling `pagination` object; continuation metadata belongs in `meta`.
- `meta.next_cursor` is a string when a further page exists and is `null` on the last page. `meta.prev_cursor`
  is a string when a page exists before the current one and is `null` at the start of the collection. Both
  keys are present in every collection response, including the first page and the last page, because a
  consumer must distinguish "no page in that direction" from "this service forgot the cursor", and an
  omitted key cannot express that difference.
- The client echoes back whichever of the two cursors it holds in the same `cursor` parameter. Direction is
  encoded inside the signed cursor, not in the parameter name, so a client cannot pair a forward boundary
  with a backward request. A route does not document backward pagination until the reversal tests named by
  `/alaa-keyset-pagination`,
  `references/70-test-list.md`, pass.
- `has_more` and `type` are not emitted. `has_more` is `next_cursor !== null` by construction, and a second
  spelling of one fact diverges the first time a service computes it from the row count instead; `type` is
  constant across every Ala keyset list and only invites clients to branch on it. Do not echo `limit`:
  the caller already knows its input and invalid input is rejected rather than silently changed.
- `meta` may carry service-declared keys the route documents: counters such as `meta.counts`, and facts about
  the page's scope or visibility such as Auth's `meta.mobile_included` and `meta.directory_scope` on the admin
  user directory. It must not carry
  `total`, `total_pages`, `current_page`, `last_page`, or `per_page`: those are offset artifacts, and a
  client that reads them builds page-number navigation the service cannot serve.
- A `links` object built from page numbers is not emitted for a keyset list. `links` stays available for
  true document navigation, per `30-trusted-ingress-and-laravel-contract.md`.

Ordering and cursor rules:
- The query orders by a stable tuple whose final component is unique, and the cursor encodes that tuple, so
  two rows with equal sort values cannot straddle a page boundary.
- The cursor is opaque and signed; clients must not parse, construct, or depend on its contents. It may
  encode private identifiers, per the identifier boundary above.

### Cursor rejection codes

Use the error envelope in `10-core-service-contract.md` and these registered codes. The decoding,
signature, expiry and context checks remain /alaa-keyset-pagination's design responsibility.

| Condition | HTTP | Code |
|---|---|---|
| Cursor cannot be decoded or its signature fails | 400 | `INVALID_CURSOR` |
| Cursor schema version is unsupported | 400 | `CURSOR_VERSION_UNSUPPORTED` |
| Cursor expiry has passed | 400 | `CURSOR_EXPIRED` |
| Bound filter, sort or scope context differs from the request | 400 | `INVALID_CURSOR_CONTEXT` |

Register these additively in the target service's committed registry. If its published code contract
conflicts, apply the compatibility/deprecation stop in `SKILL.md`; this table proves no external
registry's absence and authorizes no silent replacement.

### Admin-table offset exception

Offset is permitted only when all five conditions hold, supported by the route inventory, code,
documentation and measured query evidence. A route missing any condition uses keyset.

1. The route is mounted under an admin-only path and requires an admin permission checked at request time,
   from trusted `X-Access` per `28-backend-permission-authorization-and-role-freeze.md`.
2. The route is absent from the public gateway route table and from every published SDK and client bundle.
3. The list's size does not grow with tenant data. A table of projects, providers, permission definitions,
   or configured roles qualifies; a table of comments, courses, tickets, watch events, or notifications does
   not, however small it is today.
4. The route enforces a documented maximum reachable offset and a documented maximum page size, and rejects
   a request above either with `400` and code `INPUT_VALIDATION_FAILED`. It does not clamp.
5. The route's own documentation records `pagination: offset` together with the named operational
   requirement that makes exact totals necessary — which report, which operator workflow. "Totals are nice
   to have" and "an operator asked for totals" are not requirements. The exact-total query uses the same
   filters as the page query and is measured at production-shaped row counts, so counting does not hide
   an unbounded query behind a bounded page.

An offset route does not use the `meta` collection envelope, because `total`, `total_pages`, `current_page`,
`last_page`, and `per_page` are forbidden inside `meta` by the rule above and that rule is not relaxed here.
It declares its own response envelope in its documentation, so no consumer can mistake one shape for the
other and no shared client parser has to guess which it received.

Observable that decides whether a route has claimed the exception legitimately: a route emitting `total`,
`total_pages`, `current_page`, `last_page`, or `per_page` that is reachable without an admin permission, or
that appears in the public gateway route table, is a violation regardless of what its documentation says.
This section owns the exception conditions. /alaa-keyset-pagination owns traversal design and index/query
rationale; it points here before choosing offset rather than maintaining another authorization list.

Scope:
- A route that returns a bounded set with no paging parameters at all — a fixed catalog, a per-user session
  list — documents `paginated: false` in its OpenAPI or route documentation and returns `data` with no
  `meta.next_cursor`. A result set that grows with tenant data may not use that declaration.

Observable that decides compliance: the repository contains a keyset paginator call site for every list
route that has not recorded the five-condition exception above, no such route validates or reads
`per_page`/`page`/`offset`, and a saved example for at least one list route shows both a non-null and a
`null` value for each of `meta.next_cursor` and `meta.prev_cursor`. A repository whose own `AGENTS.md` mandates
keyset pagination while its list code calls an offset paginator, or calls no paginator at all, is
non-conforming even though its documentation is correct.

## Edge TLS termination and internal HTTP

Decision:
- By default public TLS terminates at a dedicated platform SSL handler upstream of the `gateway` service (for
  example Cloudflare, ArvanCloud, or an equivalent edge node): `ingressTls.mode: edge`. That handler forwards HTTP
  to `gateway` and is the public ingress boundary.
- The `gateway` can terminate TLS itself. One variable switches it: its direct listener on `:8443` is on only when
  `GATEWAY_TLS_ENABLED` is exactly `true` (`gateway: charts/gateway/values.yaml`,
  `docs/route-set/25-tls-cipher-policy.md`). Deploy chooses per environment; with it on, `gateway` is the public
  ingress boundary.
- Behind that boundary `gateway` and all services communicate over HTTP inside the trusted private zone. No
  backend service adds a TLS listener, certificate, or TLS-termination sidecar.
- Direct public access to service origins must remain blocked, and so must direct access to `gateway` while an
  upstream handler terminates TLS.
- A private network is a network boundary, not cryptographic service
  authentication. Preserve the contract's spoofing defenses and trusted-header
  sanitization on every ingress path.

## Internal service-to-service mTLS rollout status

Decision:
- internal service-to-service mTLS is deferred as a coordinated platform initiative until the major system components and their internal route contracts are complete
- this deferral applies to internal service hops generally; it is not a statement that the earlier entitlement-to-content concern was specifically a gateway-to-service hop
- do not block a feature or introduce bespoke per-service mTLS terminators, sidecars, certificate mounts, internal Services, or NetworkPolicies solely to complete one service while this deferral is active
- reactivate mTLS work only through an explicit platform-wide decision, or stop for a new security decision when a route would expose high-risk production traffic beyond the approved private boundary

Interim rules:
- keep internal routes private and absent from public gateway or frontend discovery surfaces
- preserve spoofing defenses, trusted-header sanitization, request correlation, timeouts, bounds, and fail-closed behavior required by the owning service contract
- document the temporary network or trusted-header assumption; do not describe a private network or an identity header as cryptographic service authentication
- do not invent a repo-local replacement authentication scheme during the deferral

## Internal hop discipline

Every rule about how long an internal hop may take, how many times it may be retried, whether it may be
retried at all, and what the caller does when the far side is unreachable lives in
`22-failure-load-and-deprecation-contract.md`. Read it before writing any internal client. The rules below
are the correlation and ownership half of the same seam.

Rules:
- preserve `X-Request-Id` and `traceparent` across internal HTTP hops
- construct every internal client with an explicit timeout and an explicit retry budget from
  `22-failure-load-and-deprecation-contract.md`; an internal call with a default or absent timeout is a
  contract violation even when the dependency is healthy
- keep trusted header parsing and normalization close to the receiving edge
- keep operational routes separate from product-facing routes
- do not proxy another service's `/api/ready` unless that dependency is an explicit approved rollout requirement
- if a service depends on shared infrastructure such as Redis or RabbitMQ, check that infrastructure directly instead of proxying another app's status
- if a frontend or service needs domain behavior from another service, use that service's public API or events; never couple directly to its tables (the schema rule in `15-deployment-and-runtime-contract.md` forbids it)
- downstream services may consume compact trusted name and location headers, but they must not fabricate display-name fields from compact ids unless another explicit source-of-truth contract owns that lookup
- backend services may keep local user projections or immutable request snapshots, but `auth` remains the source of truth for the latest identity state

## Repo-role reminders

### Frontend repository

- call gateway-facing public routes only
- never generate trusted internal headers
- never call `authz-sidecar`, `entitlement-spoa`, or OpenFGA directly

### Gateway repository

- own authentication, spoofing defense, trusted-header injection, and request-time authorization inputs
- keep request-time authorization fail-closed

### Backend service behind gateway

- consume normalized trusted context
- keep controllers and policies away from raw header parsing
- do not use allow-side `X-Authz-*` metadata as authorization input

### Entitlement repositories

- keep model/contracts in `authz-openfga`, checks in `authz-sidecar`, business truth/events in `entitlement-api`, and projection (relay and `reflector`) in `entitlement-api`
- do not turn OpenFGA into business truth

## Why this file exists

This file gives one concise picture of:
- what the public client is allowed to do
- what the gateway owns
- what backend services own
- how `content` and legacy `vod` fit during migration
- where async boundaries belong

That helps agents keep frontend, gateway, and backend work consistent instead of treating each repository as an isolated system.
