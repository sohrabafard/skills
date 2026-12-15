# Alaa Services Contract Topic Map

Use this file to choose the smallest reference file that owns the rule you need.

## Service modes

- `Mode 0 - Skill scope and onboarding view`
  - Use when the task is about whether this skill applies, what it standardizes, how to choose the service mode, auth terms acceptance, auth TOTP setup or step-up routing, or auth-specific frontend routing notes for the `auth` service.
  - Read `05-scope-service-modes-and-auth-routing.md` first.
- `Mode A - Any Ala backend service`
  - Use when the task is about `service` identity, route families, `/api/health`, `/api/ready`, readiness checks, response headers, observability event naming, the exact error envelope, what may and may not go inside `error.meta`, error-code casing and the committed code registry, or the domain event envelope and the test that decides whether it binds.
  - Read `10-core-service-contract.md` and `20-operational-and-observability-contract.md` first.
  - For a broker exchange, routing key, or queue name — including whether the message is an event or a command — read `23-queue-and-exchange-registry.md`.
  - For a Redis key — its fleet bindings of the `/alaa-data-layer` shape, TTL and registration rule, the per-service ACL pattern, or another service's registered key templates — read `29-redis-key-registry.md`.
  - Before you cache an answer, or add a write that changes a cached one, read `29-redis-key-registry.md`, *Cached answers*: it lists what each service caches, why, for how long, and which tags already flush it.
- `Mode A+ - Observability names and values`
  - Use when the task needs an exact observability name or value: an `OTEL_*` variable and its Ala default, a trace or route naming rule, an exception field name, or the current telemetry shape of a specific Ala service.
  - Read `20-operational-and-observability-contract.md` and `21-alaa-platform-observability-directive.md`.
  - For a metric name, its type, its labels, its owning service, or the rule that a metric is registered before it is emitted, read `24-metric-registry.md`; it owns every `alaa_*` name.
  - Requirement levels, gates, thresholds, alerts, Collector gateway topology, processor placement, sampling policy, label and cardinality budgets, exemplar requirement level, and Sentry policy are not in this skill. Load `/alaa-observability-soc` for those, and treat it as the winner on whether a signal is required.
- `Mode A++ - Deployment and runtime contract`
  - Use when the task is about Kubernetes/OpenShift versus Docker ownership, Docker Compose or Docker Swarm support, infrastructure source versus delivery path versus dependency topology, PostgreSQL/Redis/RabbitMQ/ClickHouse bootstrap and provisioning, target evidence and recovery, explicit shared-versus-external Postgres mode selection, shared Docker networking, hard shared-infra reuse, duplicate shared-infra prevention, `DB_PROVISION_*` separation, canonical service DNS aliases, gateway DNS or VIP behavior, key ownership, registry usage, SQLite fast-test support, or the shared `service-ci-kit` GitLab CI/CD baseline and thin-wrapper `.gitlab-ci.yml` model for Ala Laravel services.
  - Use also when the task asks which image, chart, CI include, generator, hook pack, or toolchain already exists or which project owns it; creates a new tools image, base image, hook pack, or pipeline helper; asks the role of `deploy`, `service-ci-kit`, `service-runtime-kit`, `ci-image`, the deploy-tools image, `octane-base`, `gateway`, or `client`; follows a delivery flow (new service, first deployment, update, rollback, local runtime) and needs each step's owner; reads the gateway's generated HAProxy configuration or its committed snapshots; asks which Compose or Swarm production artifacts exist; asks about a Runner, its executor, the job image, ci-image tools, or a Docker daemon in CI; or asks about manual image release, `manual-release.sh`, or publishing a service image without CI.
  - Read `16-infrastructure-services-and-delivery-artifacts.md` before `15-deployment-and-runtime-contract.md`; read `15-deployment-and-runtime-contract.md` after `10-core-service-contract.md`. A Runner, executor, job-image, CI Docker daemon, or manual image release question needs `16-infrastructure-services-and-delivery-artifacts.md` alone.
  - For enabling, disabling, or depending on gRPC, read [gRPC in the current development release](15-deployment-and-runtime-contract.md#grpc-in-the-current-development-release).
  - Before you write, run, or review the WA snapshot job (`onDemandJobs.waSnapshot`), its exit codes, or Deploy's automatic bootstrap of it, read [WA snapshot job](15-deployment-and-runtime-contract.md#wa-snapshot-job).
- `Mode A+++ - Outbound messaging provider contract`
  - Use when a service calls an external messaging provider (an SMS gateway such as Magfa, a messenger such as Bale Safir) directly: the provider adapter port and registry, outcome, error-class and transport-signal vocabulary, sender lines (`SMS_*_SENDER_LINES`), the admission order, AIMD rate, transport, account and line breaker values with their worked examples, the operator pause, the provider Redis keys, or the provider contract test suite.
  - Read `33-outbound-messaging-provider-contract.md`; pair with `/alaa-reliability-sla` for the doctrine, `/alaa-sms-provider-magfa` or `/alaa-bale-provider` for vendor wire facts, and `29-redis-key-registry.md` for the key rows.
- `Mode A+++ - Audit ledger contract`
  - Use when a service records an admin, operator or system action or a read of sensitive per-person data, exposes or consumes `GET /internal/audit/v1/events`, or when the audit collector, the audit read API, the audit record fields or the audit question catalog change.
  - Read `34-audit-ledger-contract.md`; pair with `/alaa-observability-soc` for which events must exist and their retention, `/alaa-security-review` for the audit-write boundary verdict, and `/alaa-keyset-pagination` for the feed cursor design.
- `Mode A+++ - Failure, load, and deprecation contract`
  - Use when the task is about an outbound timeout, a retry budget, backoff and jitter, an idempotency key on an internal call, what a backend does when `auth` / OpenFGA / the notification broker is unreachable, an outbox message the broker returns as unroutable, a bounded database connection pool, a pool acquire timeout, the shed-versus-queue decision at ingress, a rate limit or the client IP, a request deadline, or deprecating and removing any contract surface this skill defines.
  - Read `22-failure-load-and-deprecation-contract.md`; pair with `/alaa-reliability-sla` for the doctrine behind the values and `/alaa-data-layer` for pool mechanics inside a driver.
- `Mode B - Laravel backend service`
  - Use when the task is about Laravel API response boundaries, Resources, middleware order, public `project_id` validation and resolution, or Laravel-specific route and command expectations.
  - Read `30-trusted-ingress-and-laravel-contract.md` after the core contract.
- `Mode C - Laravel downstream trusted service`
  - Use when the service sits behind the Ala gateway, consumes sanitized trusted headers, needs to normalize `X-Project-Id`, or touches client IP, forwarded headers, or a `/metrics` route behind the gateway.
  - Read `30-trusted-ingress-and-laravel-contract.md` and pair with `/alaa-trust-gateway-auth`.
  - Read its "Dropped-bearer response marker" section before a client reads `WWW-Authenticate` on a public-path response or the gateway sets or exposes it. Before you decide who may set it on a public route, or what happens to a backend copy, read `alaa-trust-gateway-auth references/10-verification-and-ingress.md` ("The dropped-bearer marker").
- `Mode C+ - Permission catalog consumer`
  - Use when the task is about backend authorization, access levels, `X-User-Roles`, role-derived behavior, `config/permissions.php`, permission names, bitmap ids, generated service permission configs, the generated TypeScript `permission-catalog.ts`, `catalog/services.json` descriptors including `aggregate_consumers`, `X-Access` permission mapping, or catalog drift checks.
  - Read `28-backend-permission-authorization-and-role-freeze.md` for the current backend decision rule and `35-permission-catalog-and-service-configs.md` for catalog consumption; pair with `/alaa-trust-gateway-auth` and `/alaa-permission-generator`.
  - When the consumer is the frontend, also read `60-frontend-sdk-consumption-contract.md` for the unverified UI-hint boundary.
- `Mode D - Laravel auth-boundary service`
  - Use when the service itself owns the trust boundary and still must satisfy the same outward trusted-ingress behavior.
  - Read `30-trusted-ingress-and-laravel-contract.md` and `50-laravel-copy-baselines.md`.
- `Mode D+ - Auth TOTP management and forced route step-up`
  - Use when the task is about auth TOTP self-service enrollment, QR or authenticator-app setup, `AUTH_TOTP_ENABLED`, `require_totp:<purpose>`, step-up on a downstream service's route or a new step-up route, signed step-up proof tokens, local proof caching, gateway `X-TOTP-Proof` verification, the four backend-only `X-TOTP-*` headers including the advisory `X-TOTP-PROOF-REJECTED` and its `TOTP_PROOF_*` value vocabulary, step-up errors, recovery codes, or SDK/frontend retry behavior.
  - Read `32-auth-totp-and-step-up-contract.md`; pair with `/alaa-trust-gateway-auth` for gateway boundaries and `/alaa-frontend-developer` for client/SDK flows.
- `Mode E - Platform flow and boundaries view`
  - Use also when the task is about the canonical UUIDv7 `project_id` form or Auth user identity on an HTTP payload, target-user path, event, queue, SDK, gRPC, OpenFGA subject, log field, or shared-cache key; or about the dated first-release compatibility exception. Reference `25` owns identity shape, reference `22` owns the exception, and `/alaa-trust-gateway-auth` owns JWT/header mechanics.
  - Use when the task is about client -> gateway -> service flow, gateway route prefixes, the canonical gateway service-prefix map, `stripPathPrefix`, compact `rol` to trusted `X-User-Roles` projection, public prefixed routes versus service-local routes, frontend/client SDK URL composition, private versus public identifiers, keyset list pagination and the `cursor`/`limit`/`meta.next_cursor`/`meta.prev_cursor` contract, the admin-table offset exception, opaque cursor internals, service ownership, the role of `authz-sidecar` or `entitlement-spoa`, `entitlement-api`, `projector`, OpenFGA, `content` versus legacy `vod`, internal-hop discipline, or the platform-wide deferral of internal service-to-service mTLS.
  - Read `25-end-to-end-flow-and-boundaries.md`.
  - Read its "WA route family" entry before you write a WA gateway path, the WA ingest envelope project field, or a client `consumes.apiPrefixes` list.
  - Before you retire, re-key, re-parent, merge, or bulk-import an entity whose id another service stores, receives in a claim, header, OpenFGA object, event, or public API, or before a new id leaves its owner, read `31-cross-service-identifier-stability.md`; it owns the published-id rules and registry. Read its "Identifier form per layer" table before you encode, decode or compare an id in a claim, a header or an OpenFGA object.
- `Mode E+ - Request-time authorization with OpenFGA`
  - When designing a viewer's own bookmark or favorite list, read `26-request-time-authorization-openfga.md`, section "Personal bookmark and favorite lists".
  - For effective access, learner home access or project-wide grant recipients, read `26-request-time-authorization-openfga.md`, section "Effective access and learner home".
  - Use when the task is about how the per-resource decision is actually made: `authzRouteGroups`, the gateway -> `authz-sidecar`/`entitlement-spoa` `HEAD /internal/authz/check` hop, the OpenFGA `check` call and its `tuple_key`, endpoint-category to `can_*` mapping, canonical object id construction, `grant_*` vs `can_*`, the store/model/label pins, or adding or debugging a protected route.
  - Read `26-request-time-authorization-openfga.md`; pair with `/alaa-trust-gateway-auth`, `/alaa-haproxy`, and `/openfga`.
- `Mode E++ - Notification cross-service contract`
  - Use when adding or changing OTP, a manual or system campaign, a producer, or a notification template, audience, priority, or stop control.
  - Read `27-notification-service-contract.md` for Auth ownership, campaign reuse, and the retired `notification` contract. Pair with `/alaa-async-messaging` for broker delivery, `/alaa-laravel-job-rabbitmq` for Laravel jobs, `/alaa-golang` for Go producers, and `/alaa-observability-soc` for correlation.
- `Mode F - Frontend coding contract`
  - Use when frontend or host-app code consumes the `@alaa/*` SDK packages, or when building/consuming Page Kit, UI Kit, app-shell, or widgets: which package to import, app-versus-SDK responsibility for trusted headers/token/refresh, public correlation headers, UI capability hints and permission-driven rendering, props-in/events-out widget contracts, three-layer data flow, dist-only package boundaries, or island isolation.
  - Read `60-frontend-sdk-consumption-contract.md` for SDK consumption and `65-frontend-page-kit-and-widgets-contract.md` for Page Kit/widgets; pair with `/alaa-frontend-developer`, `/alaa-mono-package`, and `/alaa-security-review`.

## Cross-cutting references

Read a file below when the task needs an item its entry names, or when its entry states a condition that holds.

- `26-request-time-authorization-openfga.md`
  - The request-time authorization contract: gateway route groups, the `authz-sidecar`/`entitlement-spoa` `HEAD /internal/authz/check` hop, the OpenFGA `check` request/response, endpoint-category to `can_*` mapping, store/model pinning, and add-a-route plus debug runbooks. Pairs with `25-end-to-end-flow-and-boundaries.md` (which owns the ownership view).
- `27-notification-service-contract.md`
  - Read for Auth OTP and campaigns, when integrating a notification producer, or when checking the reserved `notification.commands` and `notif.*` contracts.
- `20-operational-and-observability-contract.md`
  - Exact `X-Request-Id` and `traceparent` rules, the structured log field contract, event and code naming, metrics-boundary rules, and `RequestObservabilityMiddleware`.
- `22-failure-load-and-deprecation-contract.md`
  - The gateway-originated request deadline and its env-controlled default, outbound timeout defaults, the retry budget with backoff and jitter, idempotency of a retried call, behaviour when a dependency is unreachable or the broker returns an outbox message as unroutable, bounded connection pools, the shed-versus-queue rule at ingress, and the procedure for deprecating a contract surface.
- `33-outbound-messaging-provider-contract.md`
  - A service's direct calls to an external messaging provider: the adapter port, outcomes, error classes and transport signals, sender lines, admission order, AIMD and breaker values with worked examples, the operator pause, provider Redis keys, and the provider contract suite.
- `34-audit-ledger-contract.md`
  - What enters the audit ledger and what stays in telemetry, the same-transaction append-only source table, the internal pull feed, the record fields, the read API scope, and the question catalog every field must answer.
- `31-cross-service-identifier-stability.md`
  - When an identifier is published beyond its owner: never renumbered, reused, or hard-deleted; archive-only retirement; importers match on the stable id; re-parenting or merging is a consumer contract change; the registry of published ids with consumer evidence.
- `23-queue-and-exchange-registry.md`
  - The event-versus-command split and its topologies, the naming grammar for every exchange and queue, the registry of every broker name in the fleet with its owner, purpose, publishers, consumers, and status, and the rule that a name is registered before it is declared in code.
- `24-metric-registry.md`
  - The `alaa_` prefix rule and naming grammar, the complete registry of every metric name with its type, labels, and owning service, the baseline set every service emits, the rule that a metric is registered before it is emitted, and the fleet's current non-conforming names with what each becomes.
- `21-alaa-platform-observability-directive.md`
  - `OTEL_*` variable names with their Ala default values, resource and propagation key names, route and operation naming rules, exception and additional field names, the never-log list, Ala Collector placement facts, and the current per-service telemetry reality table.
- `32-auth-totp-and-step-up-contract.md`
  - Auth TOTP optional enrollment, `AUTH_TOTP_ENABLED`, authenticator QR generation from `otpauth_uri`, forced `require_totp:<purpose>` route rollout, Auth-local versus downstream step-up enforcement, which TOTP codes only Auth emits, the prerequisites and evidence kinds of a new step-up route, signed proof-token issuance, client-side proof cache rules, gateway verification, the four downstream `X-TOTP-*` headers and which of them a service may act on, the gateway-owned `TOTP_PROOF_*` rejection vocabulary, challenge/retry behavior, and SDK contract expectations.
- `40-apply-checklist-and-anti-patterns.md`
  - Use before finalizing a contract change or skill-driven implementation review.
- `50-laravel-copy-baselines.md`
  - Use only when you need copy-oriented Laravel baselines after understanding the owning rules, especially for shared `project_id` / `TrustedProjectContext` validation snippets.
- `60-frontend-sdk-consumption-contract.md`
  - Client-side consumption of the `@alaa/*` SDK: import only `@alaa/sdk` + `@alaa/sdk-vue`, app-versus-SDK ownership of trusted headers/token/refresh, the client trust boundary, and correlation headers.
- `65-frontend-page-kit-and-widgets-contract.md`
  - Page Kit, UI Kit, app-shell, and widget contracts: props-in/events-out, three-layer data flow, dist-only package boundaries, and widget security.
- `95-fleet-conformance.md`
  - Not a rule file. The 2026-07-25 snapshot of which component satisfies which rule, what each
    non-conforming component must change, and what the survey could not determine. Read it when sequencing
    migration work; never cite it as a rule, because the owning reference file is the rule.
- `90-source-map.md`
  - Official-first source map for version-sensitive standards, framework docs, observability docs, and community-source limits.

## Working rule

- Start with the smallest file that owns the rule you need.
- When observability design is in scope, treat `20` and `21` as a pair: `20` owns the exact stable surfaces, and `21` owns the OTLP configuration surface and the per-service reality table; `24` owns the metric registry. Requirement levels, gates, Collector topology, and label budgets are not in either file; `/alaa-observability-soc` owns them.
- When an outbound call, retry, pool, or admission decision is in scope, read `22` for the Ala values and `/alaa-reliability-sla` for the doctrine.
- When you need to know whether a service already follows a rule, read `95-fleet-conformance.md` for the snapshot and the owning reference file for the rule. A conformance line never overrides a rule, and a repository that has moved since the snapshot overrides the snapshot.

## Companion skills

Write cross-skill calls once as `/name`, per the pack's `AGENTS.md`. These skills load on a concern no reference file keys on:

- `alaa-php-clean-code` — before implementing or refactoring any PHP.
- `alaa-crockford-base32-codecs` — shared Crockford Base32 or UUIDv7 helper assets across runtimes.
- `alaa-repo-docs` — when docs, Postman artifacts, or runbooks change.
- `alaa-frontend-doc-annotations`, `alaa-quasar-app-vite-v3` — the documentation pass on a new public
  frontend surface, and exact Quasar component or SSR shapes.
- `alaa-keyset-pagination` — before writing or reviewing a paginated list query: the ordering tuple, the
  index, the continuation predicate, the signed cursor, and the hard cases. This skill keeps the wire shape.
- `alaa-prompting-guide` — every model, effort, prompt, skill, or agent-definition question. This skill
  names no model anywhere.

## Owned by another skill

`SKILL.md` owns the conflict rule for these owners. Maintainers delete the weaker statement in this skill rather than keep it as a second opinion.

- **`alaa-observability-soc`** owns every observability requirement level, gate, threshold, alert, Collector
  topology and processor placement, metric label allow and deny list, resource-identity policy, exemplar
  requirement level, and Sentry policy. This skill keeps every metric, log field, event, code, and `OTEL_*`
  name together with its default value.
- **`alaa-reliability-sla`** owns timeout, retry, circuit-breaker, backpressure, and error-budget doctrine —
  why a value exists and how to choose it. This skill keeps the Ala values and the wire behaviour in
  `references/22-failure-load-and-deprecation-contract.md`.
- **`alaa-security-review`** owns security review checklists and verdicts, the general fail-closed doctrine,
  and the general rule that allow-side authorization metadata is never an authorization input. This skill
  keeps the exact header names, envelope shapes, and the fail-closed wire contract those rules act on.
- **`service-runtime-kit-governance`** owns which generator variable expresses each runtime value and which
  kit version ships it. This skill keeps the canonical shared-infra names, the host-port table, and the
  reuse-or-fail-fast obligation.
- **`alaa-laravel-architecture`** and **`alaa-php-clean-code`** own PHP and Composer package selection and
  framework idiom. This skill keeps middleware order, class and helper names, and response boundaries.
- **`alaa-docker-production`**, **`alaa-k8s-helm`**, **`alaa-haproxy`**, and **`alaa-gitlab-ci-cd`** own
  the mechanics of containers, clusters and charts, proxies, and pipelines; **`caas-arvan-kuber`** owns Arvan
  CaaS platform facts. This skill keeps the Ala fleet policy.
- **`alaa-async-messaging`** and the Laravel driver skills **`alaa-laravel-job-rabbitmq`** and
  **`alaa-laravel-rabbitmq-ext-amqp`** own broker prefetch, acknowledgement
  mechanics, DLQ handling, and consumer tuning. This skill keeps the exchange, queues, routing keys, and
  envelope.
- **`alaa-data-layer`** owns pool mechanics inside a driver and persistence invariants. This skill keeps the
  pool bounds and the acquire timeout.
- **`/alaa-minio-object-storage`** owns the object store as a platform component: the
  bucket, the tenant scope carried inside an object key, lifecycle and retention policy, storage-credential supply and
  rotation, and presigned-URL issuance. Load it when shaping a bucket, writing a lifecycle or retention policy,
  scoping an object key to a tenant, granting or rotating a storage credential, or issuing a presigned URL.
- **`alaa-keyset-pagination`** owns the pagination design method: choosing the traversal mode, the sort
  allowlist, the ordering tuple and its unique final component, the composite index, the row-value
  continuation predicate, the signed cursor's payload and context binding, and the nullable, mutable, and
  backward-traversal cases. This skill keeps the wire shape those decisions produce — `cursor`, `limit`,
  `meta.next_cursor`, `meta.prev_cursor`, the forbidden `meta` keys, and the admin-table offset exception.
- **`alaa-system-design`** owns *when* a contract shape is decided and by what procedure: the rule that the shape is
  settled in a design record and committed before the code that satisfies it, where the boundary the contract sits on
  runs, and which component owns each datum crossing it. This skill keeps the shape itself — the envelope, header,
  event, code, and identifier a decided contract must use. Read it before adding a surface, not while adding one.
- **`alaa-prompting-guide`** owns model/effort capability evidence and runtime mechanics; the runtime orchestrator owns actual task allocation for every authority role.

## Maintenance rules

- Keep `SKILL.md` routing-first; every exact contract detail lives in `references/`.
- State each rule in exactly one file. When a rule appears twice, delete the weaker statement and leave a
  one-line pointer to the owner.
- Change a route, header, event, code, metric, permission, or queue name only through the deprecation
  procedure in `references/22-failure-load-and-deprecation-contract.md`.
- Never pin a tool, kit, or library version in this skill. Name the skill that owns the version instead, because a
  version pin in a contract file goes stale silently and is then copied forward as authoritative.
- When a change touches a contract owned jointly with a companion skill, update that skill in the same
  effort and record the split in *Owned by another skill* above.
- Record conformance in `references/95-fleet-conformance.md`, never in a rule file. When a change makes a
  service conform, or a new rule leaves the fleet behind, update that snapshot in the same effort. It is
  evidence, not contract: it states no rule and overrides none.
