# Fleet Conformance Snapshot — 2026-07-25

This file is **not a rule file**. It states no contract and overrides nothing. Every rule it references is
owned by a numbered reference file, and that file wins in every case. This file records one thing: which Ala
component satisfies which of those rules on 2026-07-25, and what each component that does not must change.

Read it when you are planning migration work, sequencing a fleet change, or deciding which repository to
open first. Do not read it to learn a rule; open the owning file named beside the rule.

**Amended 2026-07-25, same day.** The owner ratified the twelve disagreements below with six amendments,
and applying them required a second evidence pass. That pass re-read metric-name constants and broker
configuration in the seven surveyed repositories, and read two repositories the original survey did not
cover at all: `notification` and `notif`. Findings from it are marked *second pass* and carry their own
evidence; they resolve several rows the first survey left UNDETERMINED and overturn one of its readings. The
second pass recorded no commit SHAs, so its findings are dated rather than pinned.

**Amended 2026-11-04 and 2026-12-16.** Rows for paused and retired services are historical. See "Paused and retired services" in `05-scope-service-modes-and-auth-routing.md`.

**This snapshot goes stale.** It was produced from a survey of seven repositories at the commits below and
is accurate to nothing else. A conformance claim here that contradicts the repository in front of you means
the repository moved and this file did not; the repository wins, and the change that moved it updates this
file in the same effort.

**Amended 2026-10-21, policy only; no consumer re-survey.** The approved target user identity is Auth's
existing `users.uuidv7`, canonical lowercase hyphenated UUIDv7, across public and cross-service surfaces.
`users.id` remains private to Auth; local numeric keys remain permitted behind explicit UUID mappings.
OpenFGA user subjects use `user:<canonical UUIDv7>`. This session verified the Auth bootstrap mapping
`users.id=1` -> `01a14099-6210-7243-8687-d7b5fb9772ed` in
`Auth <repo>/database/seeders/AuthAdminUserSeeder.php` (`USER_UUIDV7`). This is source evidence, not
evidence that any downstream runtime migrated. The numeric behavior
recorded below remains historical observed drift; all non-Auth runtime migration status is unverified and
pending. No other repository was re-audited for this amendment.

**Amended 2026-11-04, gRPC policy and WA source evidence only.** Fleet adoption of the
[gRPC release policy](15-deployment-and-runtime-contract.md#grpc-in-the-current-development-release)
is pending verification. The user approved retaining WA's native Vector API under the infrastructure
tool allowance. WA's Vector 0.61 configuration enables one API listener on port 8687 for HTTP health
and gRPC tooling. Evidence: WA `<repo>/docker-compose.yml:4`, `<repo>/vector/wa-vector.yaml:10-12`,
and `<repo>/charts/wa/files/wa-vector.yaml:10-12`. This decision concerns the protocol. Exposure of
unauthenticated tap on that listener was not remediated or verified at runtime in this change.

**Amended 2026-11-27, policy only.** The owner recorded the
[PostgreSQL version baseline](15-deployment-and-runtime-contract.md#postgresql-version-baseline). Fleet adoption and
PostgreSQL 19 compatibility were not assessed in the skill update.

| Component | Surveyed commit |
|---|---|
| `auth` | `2d062c2d843b7c502409e19599cd9b0c6336150b` |
| `comment` | `2a87f3986963bf5eefd04884aa2a807c046e1e00` |
| `content` | `922c5662c8e787c809184a065fa591f3296df9b4` |
| `entitlement-platform` (`entitlement-api`, `authz-sidecar`; `projector` retired 2026-11-01) | `20ba532322fa599d285bd3316b9eb87870104ea` |
| `gateway` | `779aea869315a5853d49de264a99bb2df6087550` |
| `wa` | `691baf4473a78013087d4f5397fd2e9978b472ac` |
| `alaa-go-chi` kit | `f166b57e579e0dedf4a2954944f98d42d9538fd6` |

## Infrastructure delivery source snapshot — 2026-11-04

Source review at deploy commit `63f6b721f3c610f06fe3a94732a15b8e09cc166b`, with a clean checkout. This records source capability, not publication, effective image adoption, running infrastructure or target acceptance. Recheck the named owners before reuse. The policy owner is [Infrastructure lifecycle and evidence contract](15-deployment-and-runtime-contract.md#infrastructure-lifecycle-and-evidence-contract).

| Surface | Observed source and limit | Owner evidence in deploy |
|---|---|---|
| Shared development stack | Defines PostgreSQL, Redis, RabbitMQ and Adminer; no ClickHouse service in this file. This is a local bootstrap gap, not evidence ClickHouse is absent elsewhere. Image pins belong to the manifest, not this snapshot. | `<repo>/docker-compose-dev-only-infra.yaml`; `<repo>/docs/readme/20-local-infrastructure.md` |
| Central Compose | Treats ClickHouse as external infrastructure. `clickhouse: {}` enables egress, infrastructure host mappings and CA integration; it creates no server and derives no connection env. Superseded by the 2026-11-14 owner ruling below: a service derives its ClickHouse address inputs through `sharedInputs`; not re-read in deploy source. | `<repo>/scripts/lib/central_compose_assembly.py`; `<repo>/docs/service-contract/25-clickhouse-delivery.md` |
| ClickHouse schema delivery | Compose schedules the job before workloads; skip depends on a matching previous successful published digest and fresh history. Kubernetes has a separate operator Job and release-script evidence check using Job UID, image digest and contract SHA. These capabilities do not establish WA registration or a successful target run. | `<repo>/scripts/lib/central_compose_deploy.py`; `<repo>/docs/service-contract/25-clickhouse-delivery.md` |
| Infrastructure certificates | Compose has manual collection, operator fingerprint verification and container CA injection for PostgreSQL, Redis, RabbitMQ and ClickHouse. Kubernetes parity for this CA workflow is proposed, not implemented. Host OS trust is not changed. | `<repo>/scripts/lib/central_infra_certs.py`; `<repo>/docs/delivery-topology/80-trust-and-versioning.md` |
| Persistence and recovery | Development services use persistent volumes and healthchecks; Redis uses AOF and RabbitMQ a stable hostname. Ordinary `down` retains volumes; volume removal is destructive. Central Compose has process restart policies, not unhealthy-container autoheal. No ClickHouse backup/restore or recovery-objective proof was collected. Deploy-directory backups may contain secrets and need encryption or exclusion. | `<repo>/docs/readme/20-local-infrastructure.md`; `<repo>/docs/delivery-topology/40-runtime-and-migrations.md`; `<repo>/docs/runbook/74-central-compose/30-host-and-recovery.md` |
| Target readiness | EO-59 still records unknown ClickHouse listeners, transport, DDL access and firewall inputs. This review made no live connection and settled no server topology, effective settings, protected-data or replay-coverage fact. | `<repo>/docs/employer-open-items.md`, EO-59 |

## Connection path policy amendment — 2026-12-07

The user split the pool rule into a direct PostgreSQL connection and PgBouncer in transaction mode; the change is recorded in `alaa-8idzl`.
The current values are owned by [Bounded connection pool](22-failure-load-and-deprecation-contract.md#bounded-connection-pool).
This amendment changes policy only. Consumer configuration and runtime enforcement were not changed.
Not conforming to the `20` second pooler wait, read 2026-12-07: class Laravel sets `DB_POOL_QUERY_WAIT_TIMEOUT_SECONDS` to `1` with an allowed range of 1 to 10 (`deploy: values/classes/laravel.yaml`); class go sets no value, so its pooler keeps the PgBouncer default (`deploy: CHANGELOG.md`, 2026-11-29 entries).

## Pool acquisition policy amendment — 2026-11-05

The user corrected the pooled connection acquisition ceiling; the correction is recorded in `alaa-xvei`.
The current value is owned by [Bounded connection pool](22-failure-load-and-deprecation-contract.md#bounded-connection-pool).
This amendment changes policy only. Consumer configuration and runtime enforcement were not changed or re-verified.
Earlier acquisition observations below remain historical evidence, not proof of adoption.

## Topology deployment adoption — 2026-10-24

This amendment records local implementation and isolated real-broker validation under `alaa-ubec`, not a fleet re-survey, production deployment, or release proof.

| Component | Local implementation | Contract integration | Evidence and limits |
|---|---|---|---|
| `auth` | Implemented locally: `php artisan broker:topology ensure`, `export-admin`, and `verify`; explicit `AUTH_BROKER_TOPOLOGY_MODE=full` or `restricted` | **BLOCKED**: deploy's `<repo>/schemas/service-contract.v1.json` permits only `preDeployJobs.migrate` with `additionalProperties: false`; `alaa-csmd` owns schema expansion | Auth `<repo>/docs/ops/sms-magfa-cutover.md`, Broker topology; `<repo>/app/Console/Commands/BrokerTopologyCommand.php`; `<repo>/runtime/hooks/after-migrate/ensure-sms-command-topology.sh`. Full-mode `verify` fails when policy or topology-object inspection is unavailable. Only restricted mode warns and exits 0 when management inspection is unreadable; policies remain unverified and require separate administrator verification before delivery. Command/model evidence: `<repo>/app/Services/Messaging/BrokerTopology.php`; regression evidence: `<repo>/tests/Feature/BrokerTopologyCommandTest.php`. Final independent SQLite suite: 2713 tests, 40693 assertions, zero errors or failures, 125 skips, and two notices. Fresh local RabbitMQ validation in a source-mounted runtime image on the Docker network passed one test with 35 assertions; isolated fixture cleanup was verified. Evidence: `alaa-ubec` artifacts `final-exhaustive.log`, `final-live-summary.json`, and `final-fixture-cleanup-check.json`. No contract-declared topology job, running-app-container validation, packaged-image validation, production deployment, or release proof. |
| `deploy` | Implemented locally under `alaa-csmd` (2026-10-24): `preDeployJobs` is a map of named `{command}` jobs (`^[a-z][a-zA-Z0-9]{0,31}$`, `migrate` required for class laravel); Compose runs every migrate, then each service's other jobs by name, before workloads; keeps each job output as `cd-artifacts/pre-deploy/<service>/<job>.log`; refuses `PRE_DEPLOY_UNVERIFIED` on a `verification=incomplete` line unless `PRE_DEPLOY_ACCEPT_UNVERIFIED=true`; shared variable `BROKER_TOPOLOGY_MODE` (`full`/`restricted`, default `restricted`) fills `<PREFIX>_BROKER_TOPOLOGY_MODE` | Unblocks the `auth` row once its contract declares the jobs; service contracts not yet changed | Deploy `<repo>/docs/delivery-topology.md`, Pre-deploy jobs; `<repo>/values/derived-inputs.yaml` `sharedInputs`; EO-55. Static and unit evidence only; no GitLab run, live broker or Helm hook execution. |

## Published identifier stability — 2026-11-09

Source reading only, against `31-cross-service-identifier-stability.md`. No runtime was observed.

| Component | Observation | Evidence |
|---|---|---|
| `auth` location ids | Published as bigint primary keys with no separate public id, so they do not follow the private-versus-public boundary in `25-end-to-end-flow-and-boundaries.md`. Whether the owner accepts the key as the public id: `NEEDS_CONFIRMATION`. | `auth: database/migrations/2026_03_10_120500_bootstrap_postgres_schema.php:36-119`; `authz-openfga: platform/openfga/contracts/authorization-contract.yaml:385-412` |
| `auth` location CSV importer | Never re-keys or deletes: it looks up each row's existing id by normalized name in the seed data files, fails on a missing id, and upserts on `id`. The match is by name, not by the stable id. | `auth: app/Services/Location/LocationHierarchyCsvDataset.php:41-66,249-269`; `app/Repositories/Location/DatabaseLocationHierarchyWriteRepository.php:73` |
| `auth` admin location update | Accepts a changed parent id after parent-consistency checks and records only the local audit event `auth.admin_catalog.record_updated`; no consumer announcement. | `auth: app/Services/Admin/AdminCatalogService.php:103-147,405-470` |
| `auth` location announcements | The authz-openfga contract expects auth to announce location create, update and delete before the seed is regenerated; no such auth event was found. Until regeneration, an unseeded leaf fails closed. | contract `:758,766`; search of `auth: app/Services/Messaging` |
| `comment-service` targets | Stores `target_ref` as `<type>:<id>` and accepts any identifier form; only the sidecar enforces UUIDv7 for course, set and content on authorized routes. | `comment-service: app/Support/Comment/CommentContextRef.php:17,72-75`; `authz-sidecar: internal/decision/codec.go:30-37` |

## Location zero handling across the checker hop — 2026-11-09

Source reading only. The rule is owned by [Location context](26-request-time-authorization-openfga/30-sidecar-and-openfga-check.md#location-context).
The three components treat a null location level differently, so no single spelling passes all of them.

| Component | Behaviour for a null level | Evidence |
|---|---|---|
| `auth` | Always emits all six `loc` fields; null or non-positive becomes `0`. | `auth: app/Services/Auth/TokenService.php:726-753` |
| `gateway` | `0` becomes an absent `X-Location-*` header; empty `fn` or `ln` also becomes absent. | `gateway: charts/gateway/templates/configmap.yaml:1549-1557` |
| `authz-sidecar` | Absent header: 400 `AUTH_NAME_OR_LOCATION_HEADER_REQUIRED` before any OpenFGA call. `0` would be valid source-null but never arrives. Result: a token with any zero level is refused on every sidecar-protected route. The owner accepts this gap for now; a cross-service feature request for non-location rules is being filed. | `authz-sidecar: internal/decision/location.go:82-137`; `internal/decision/engine.go:311-313,634-643` |
| `entitlement-api` | Accepts an absent header; rejects `"0"` with 422 `SUBJECT_CONTEXT_INVALID`. Forwarding `0` from the gateway to fix the sidecar would break it. | `entitlement-api: internal/authz/context.go:224-263,290-298` |
| `authz-openfga` redesign | Plan items 1-3 (contextual tuple per positive level and country, gap detection, new `AUTHZ_LOCATION_INCOMPLETE`) await owner approval; items 4-5 (full stored seed below `ostan`) are approved. The sidecar still implements the leaf-only rule. | `authz-openfga: docs/_agent_plans/20261031-033500_full-geography-topology-seed-below-ostan.md:11` |

## No rate limit keyed on client IP — 2026-11-12

Source reading only, against `22-failure-load-and-deprecation-contract.md`. No runtime was observed.

| Component | Observation | Evidence |
|---|---|---|
| `auth` | Behind: the OTP-verify, refresh and OTP-request limiters key on the client IP. Migration is owned by auth (Beads `alaa-haz4.10.1.1` decision gate). | `29-redis-key-registry.md` rows `auth:sensitive-attempts:v1:auth:otp:verify:<ip>`, `auth:otp:request:<ip>`; `auth: app/Providers/AppServiceProvider.php:58`, `app/Http/Controllers/Api/Auth/AuthController.php:112-123,267-301` |
| `gateway` | Conforms: no IP-keyed rate limit; the `rateLimit` block stays in the chart, disabled. | gateway merge `823e53a` (Beads `alaa-2nv79`): `charts/gateway/values.yaml` `rateLimit.enabled: false`; no client-address stick table in `snapshots/*.haproxy.cfg` |
| `content`, `comment-service` | Unverified: no source reading for IP-keyed limits. | none |

## Optional bearer, one `/wa` prefix, guest tenant — 2026-11-14

Source reading only, against the owner rulings of 2026-11-14 recorded in
`alaa-trust-gateway-auth references/10-verification-and-ingress.md`, `25-end-to-end-flow-and-boundaries.md`
and `30-trusted-ingress-and-laravel-contract.md`. No runtime was observed.

| Component | Observation | Evidence |
|---|---|---|
| `gateway` | Conforms in local commits: optional bearer on every public path, one public list in every profile, WA under `/wa`, no `/wa-reports`. The dropped-bearer marker (`WWW-Authenticate` cleared, then set with `error_description` `expired` or `invalid` on an optional bearer) is committed on local main; deployment not confirmed. | gateway `4de96f3`, `0ffc1e5`, `df5ba2d`, `52f9edd`; `<repo>/charts/gateway/templates/configmap.yaml`; `<repo>/docs/BIG_PICTURE.md` |
| `wa` | Conforms in local commits: guest tenant from the envelope, user id only from `X-User-Id`, location scope captured, trusted user and scope discarded on a guest batch. Behind: Vector still listens on `/ingest/v1/events` while the gateway forwards `/wa/ingest/v1/events` (Beads `alaa-8sg2v`). | wa `7c21e51`, `8c64286`; `<repo>/docs/DECISIONS.md` decision 35; `<repo>/vector/wa-vector.yaml` |
| client | Conforms in local commits: the envelope project field on every WA envelope, the `consumes.apiPrefixes` list, and the SDK's reaction to the marker. | client `71487628`, `05f5001a`, `aacf4adc`; `<repo>/deploy/service.yaml` |

## 2026-11-14 owner rulings

Source reading only where a commit is named; no runtime was observed and no deployment is confirmed. The rules
live in `alaa-trust-gateway-auth` references `10`, `20`, `40` and `50`, `15-deployment-and-runtime-contract.md`
and `30-trusted-ingress-and-laravel-contract.md`.

| Surface | Observation | Evidence |
|---|---|---|
| `X-Admin-Scopes`: `asc` projection, sanitize on every route, service readers | Gateway projection and sanitize: source reading at the named commits. Readers: unverified; the `alaa-go-chi` kit's `TrustCtx.AdminScopes()` was not read here, and no service reader was surveyed. | gateway `c0230d4`, hardened `3527962` |
| `Authorization` deleted before WA ingest | Source reading at the named commit. Deletion on every other public path except logout is planned after launch. | gateway `a8f4d7d` |
| ClickHouse fleet variables (`CLICKHOUSE_HOST`, `CLICKHOUSE_PORT`, `CLICKHOUSE_HTTP_PORT`, `CLICKHOUSE_TRANSPORT`) | Unverified: no kit configkit, deploy `sharedInputs` or consumer source was read. | none |
| Class `go` naming in `deploy/service.yaml` (`serviceNameIsRelease`, `<service>-<workload>`, `{serviceName}:{containerPort}`) | Unverified: no deploy, gateway or consumer source was read. | none |

## 2026-12-04 owner rulings

Status on 2026-12-04 as reported in Beads; source was not re-read here. Every change below is local and
unreleased; none is deployed. The rules live in `22-failure-load-and-deprecation-contract.md` (unroutable
outbox), `15-deployment-and-runtime-contract.md` (WA snapshot job) and
`alaa-observability-soc references/60-sentry-and-profiling.md` (Sentry data policy).

| Surface | Observation | Evidence |
|---|---|---|
| Unroutable outbox, `comment` | Merged locally 2026-12-04 (`comment-service` `6a39589`). Code `OUTBOX_PUBLISH_UNROUTABLE`; `alaa_queue_messages_published_total` outcome values `published`, `unroutable` (one per broker return), `unavailable`, `misconfigured`. Episode dedupe is in worker memory, so a recycled worker captures a continuing episode again. Since `91cfaa4` an episode counts as raised only once Sentry accepted the event (sentry-php 4.38.0 still returns an EventId for a 429 or 503 with an empty body; with a body it returns null); a refused send retries after a per-process pause of at least 60 s. A full broker outage stops the queued publisher, so since `776c451` the scheduler raises the same issue after 300 s of failed dispatches, with the episode in the cache; combined Redis and RabbitMQ loss raises nothing from that path. `content` reports retrying on a missing EventId only (content session, not surveyed). | Beads `alaa-9t7d0.4` (open for live acceptance), `alaa-9t7d0.13` |
| Unroutable outbox, `content` | Merged locally (`content` `32e301c`, reported by the content session); code and outcome values not surveyed. | Beads `alaa-nlo9s.7` |
| Unroutable outbox, `auth` | Merged locally (`auth` `e7b839a8`): one broker call per unbound type per pass, no attempt consumed, every due row of the type held with `min(600, max(60, age/2))`, one aggregated `OUTBOX_EVENT_CONSUMER_UNBOUND` line with `held_rows` and `hold_failed`; outcome `unroutable` once per broker return; `outbox_events.last_error` gains the value `publish_stuck`. Address keys with any prefix are still sent to Sentry (`alaa-x59dr`). | Beads `alaa-1akzu.8`, `alaa-vcre9`; commit `e7b839a8` |
| WA snapshot job | Deploy's automatic bootstrap and the WA side are pending. `content` and `comment` conformance not surveyed. | Beads `alaa-9t7d0.6` |
| WA snapshot job, `entitlement-api` | Not bound by the ruling; in progress, not merged. Exits `0`, `1` failed, `2` usage error or previous run pending, `4` lock held; no `5`, because it locks in PostgreSQL. | lead dispatch; no Beads record read |
| Sentry data policy, `auth`, `content`, `comment` | Not surveyed. | Beads `alaa-9t7d0`, `alaa-nlo9s.6` |

## Audit ledger — 2026-12-07

Read-only source survey on 2026-12-07 against `34-audit-ledger-contract.md`; nothing was run. No service exposes
`GET /internal/audit/v1/events` yet. Rows marked unverified were not read.

| Service | Recorded today | Gap against the contract | Evidence |
|---|---|---|---|
| `auth` | `audit_logs` (`AuditLogService::record`): roles, permissions, admin scopes, TOTP, sessions, campaigns, profile, registration policy | Step-up proof id only in `metadata` (`step_up_proof_id`); no `permission_used`, `request_id` or `trace_id` column; actor stored as the internal integer; non-`required` records can be skipped; refused admin actions are log-only | `app/Services/AuditLogService.php:35-77`; `app/Services/Authorization/*Service.php` |
| `entitlement-api` | `grant_revisions` (allow and deny, actor, reason, `request_id`, `trace_id`, `source_command_id`), linked by `grant_revision_id` through `grant_reflection_tasks` to the reflection outcome | No TOTP proof id or permission column; `POST /api/v1/admin/expansions/object-access` has no audit row; `explain-*` and `effective-by-subject` reads are log-only (`security.audit.attempt`) | `migrations/000001_phase_02_write_path.up.sql`; `migrations/000026_*.up.sql`; `internal/httpserver/access_observability.go:33` |
| `content` | `controlled_operation_audit_logs` for bulk operations only | Direct admin create, update and delete of course, set, content, timepoint, goal and source have no audit row | `routes/api.php:87-132` |
| `comment-service` | `moderation_actions` | Target closure and reopen and the moderator roster have no audit row; no `request_id`, `trace_id` or TOTP | `app/Services/TargetClosureService.php:57` |
| `news` | `news_audit_log` in the same transaction, with `request_id` | Step-up proof id not stored; reader-list and visibility-diagnostics reads are log-only | `db/migrations/00001_news_schema.sql:83`; `internal/infrastructure/secevents` |
| `wa` | nothing | Per-member report and member-list reads have no audit record | `docs/contracts/wa/openapi.yaml` (`/api/v1/reports/members`, `/members/{member_id}`) |
| `authz-sidecar` | cache-clear log events only | No durable row; `authz.cache.clear_refused` is sampled | `internal/httpserver/clear_audit.go` |
| `authz-openfga`, `tusd`, deploy and operator actions | unverified | Model activation, file deletion, deploy, direct database change, Redis flush and broker replay need a ledger record | none |

## How to refresh this file

**2026-10-18 ownership consolidation, no consumer re-survey.** Pagination defaults moved from keyset
to reference 22 without changing their applicability; cursor rejection codes moved into reference 25.
The offset exception preserves its five guards and now includes the filtered, measured exact-total query
requirement. Browser/cache requirement unions and the approved phone-derivative gate are owned by
/alaa-observability-soc; container baseline/default exceptions remain /alaa-security-review's. Adoption
and live gateway timeout output were not revalidated. Treat every consumer's conformance to these
clarifications as unproven until its source and required observations are checked; this note certifies
no runtime change.

Re-run the same twelve-section survey against each repository, one repository per run, answering from
executable code and committed artifacts with `file:line` evidence, and marking anything unproven `ABSENT` or
`UNDETERMINED` rather than inferring it. The sections are:

`SERVICE` (name, language and framework with version, runtime, surveyed commit SHA), then
`1. ERROR CONTRACT`, `2. HTTP SURFACE`, `3. IDENTIFIERS`, `4. AUTH AND TRUST`, `5. EVENTS AND ASYNC`,
`6. FAILURE BEHAVIOUR`, `7. CONCURRENCY AND LOAD`, `8. OBSERVABILITY`, `9. DATA`, `10. CONTRACT ARTIFACTS`,
`11. WHAT THIS SERVICE THINKS THE RULES ARE`, `12. DRIFT AND GAPS FOUND`.

Two survey habits are what made this file usable, so keep them: section 11 asks the repository what it
believes the shared rule is, which is how a doc-versus-code conflict becomes visible; and section 3 asks the
surveyor to *search* for internal identifier exposure rather than assume there is none.

## Index: the twelve ratified disagreements, the six amendments, and where each rule now lives

| # | Rule | Owning file | Conforms | Does not conform |
|---|---|---|---|---|
| 1 | Single error envelope `{"error":{status,code,message,meta}}` | `10-core-service-contract.md` | `comment`, `content`, `entitlement-api`, `gateway`, kit | `auth`, `wa` |
| 2 | Error codes are UPPER_SNAKE, in one committed registry | `10-core-service-contract.md` | `comment`, `content`, `entitlement-api`, kit (casing) | `gateway`, `auth` (casing); `auth`, `content` (registry) |
| 3 | Keyset cursor pagination, `cursor`/`limit`, `meta.next_cursor` | `25-end-to-end-flow-and-boundaries.md` | kit; `entitlement-api` (keyset, cursor field unproven) | `auth`, `comment`, `content` |
| 4 | Public payloads carry public identifiers; one actor exception | `25-end-to-end-flow-and-boundaries.md` | `entitlement-api` (HTTP path), kit | `comment`, `auth`, `content` |
| 5 | One domain event envelope (`message_*` field vocabulary) | `20-operational-and-observability-contract.md` | none | `auth`, `content`, `comment`, `entitlement-api`; kit is closest |
| 6 | Exchange `<service>.events`, routing key is `message_type` verbatim | `23-queue-and-exchange-registry.md` | none | `auth`, `content`, `entitlement-platform`, `comment`; kit enforces no format |
| 7 | A service that authorizes reads `X-Access` | `28-backend-permission-authorization-and-role-freeze.md` | `comment`, `content`, `entitlement-api`, kit | `auth` |
| 8 | One request deadline, originated by the gateway from env and decremented per hop | `22-failure-load-and-deprecation-contract.md` | none | all seven; `gateway` owns the change that unblocks the rest |
| 9 | Every application metric name begins `alaa_` | `24-metric-registry.md` | `auth`, `content`, `comment` (*second pass*) | Go services on `alaa-go-chi` (every kit-emitted name is `alaa_`-prefixed, `obskit/metricnames.go`, `ctlopskit/metrics.go`, `bulkkit/metrics.go`, `rediskit/metrics.go`, `chkit/metrics.go`, `filterkit/metrics.go`) | `entitlement-platform` (*second pass*); `gateway`, `wa` unproven |
| 10 | Readiness `checks` is an object keyed by check name, each item carrying `required` | `10-core-service-contract.md` | `comment`, `content` (*second pass*, both fields evidenced), Go services on `alaa-go-chi` (`readykit` marshals `checks` as an object keyed by check name, each item `status`, `required`, `code`, `message`) | none evidenced |

Two further findings, same status as the ten:

| # | Rule | Owning file | Conforms | Does not conform |
|---|---|---|---|---|
| 11 | Every consumer sets explicit prefetch | `22-failure-load-and-deprecation-contract.md` | `entitlement-api` (50; `projector` retired 2026-11-01) | `comment`, `content`, `auth`, kit |
| 12 | The gateway is the only end-user token verifier | `25-end-to-end-flow-and-boundaries.md` | all seven | none — freeze it |

Six obligations the amendments created on 2026-07-25. They are new, so the fleet is behind on all of them by
construction; that is not a defect in the services, it is what a new rule looks like on its first day.

| # | Rule | Owning file | Conforms | Does not conform |
|---|---|---|---|---|
| 13 | `error.meta` carries only permitted detail, and one `code` produces one `meta` key set | `10-core-service-contract.md` | none proven | every service that emits an error envelope; no repository has a per-code `meta` fixture |
| 14 | Every exchange and queue is registered before it is declared | `23-queue-and-exchange-registry.md` | none | all; the registry was created today, so every existing name is registered retroactively and every new one is not |
| 15 | Every metric is registered before it is emitted | `24-metric-registry.md` | none | all; same reason as #14 |
| 16 | `project_id` is UUIDv7 on payload, event, log field, and cache key | `25-end-to-end-flow-and-boundaries.md` | `entitlement-api` (UUIDv7 in events) | `auth` (`"project_id": 42` in the outbox envelope); `comment` (numeric `project_id` in resources); log-field and cache-key form unproven everywhere |
| 17 | `meta.prev_cursor` present and `null` at the start of a collection | `25-end-to-end-flow-and-boundaries.md` | none | all; the key did not exist before today, and the kit does not yet always render `meta.next_cursor` either |
| 18 | The gateway originates `X-Request-Deadline-Ms` from `GATEWAY_REQUEST_DEADLINE_MS` | `22-failure-load-and-deprecation-contract.md` | none | `gateway`; every other service is blocked on it and falls back to its own route default until it ships |

Two obligations added 2026-07-29, when the TOTP step-up rejection surface was registered. The emitting half
of #19 landed the same day; the rest of both rows is still ahead of the fleet.

| # | Rule | Owning file | Conforms | Does not conform |
|---|---|---|---|---|
| 19 | The gateway sets `X-TOTP-PROOF-REJECTED` on a presented-and-rejected proof, and a service acts on it only to change a message | `32-auth-totp-and-step-up-contract.md` | `gateway` (emits it, sanitizes it from client input, and proves presence, value, and absence at runtime) | no backend reads it, and no service that emits `TOTP_STEP_UP_REQUIRED` carries `meta.proof_rejected` yet — that key lands fleet-wide in one change or not at all |
| 20 | The gateway exports `alaa_gateway_totp_proof_verifications_total` | `24-metric-registry.md` | none | `gateway`; its Vector configuration has no `log_to_metric` transform, so step-up rejection alerting is log-search-only while the `auth` half of the same flow is a counter |

One obligation was added on 2026-08-12 after the owner selected network-only admission for service metrics.
No repository was re-surveyed for this amendment, so conformance remains unproven until each target's
application guard and rendered deployment exposure are checked together.

| # | Rule | Owning file | Conforms | Does not conform |
|---|---|---|---|---|
| 21 | The central scraper calls each private `GET /metrics` directly, with no application-layer credential or source-IP allowlist and no public gateway route | `21-alaa-platform-observability-directive.md` | none proven | `auth`, `comment`, `content`, and the `alaa-go-chi` kit require a fresh application-plus-deployment conformance pass |

One row was added on 2026-11-16, when `32-auth-totp-and-step-up-contract.md` separated Auth-local from
downstream step-up enforcement. No repository was re-surveyed and nothing was run. Each cell comes from the
cited file at the cited commit, and deployment is unconfirmed for all of it.

| # | Rule | Owning file | Conforms | Does not conform |
|---|---|---|---|---|
| 22 | A downstream step-up guard decides from the three verified headers and denies unusable metadata with `403 TOTP_STEP_UP_REQUIRED` and `meta.purpose` | `32-auth-totp-and-step-up-contract.md`; the denial conditions are in `/alaa-trust-gateway-auth` `references/30-fail-closed-cases.md` | none proven in full | undecided for `content` and the kit, pending the owner questions below; `comment` has no guard |

Evidence and open owner questions for #22:
- `content` (`ef78156`) gates bulk approve and execute through ControlledOps, with namespaced codes and no
  `TOTP_STEP_UP_REQUIRED`: `403 CONTROLLED_OPERATION_TOTP_REQUIRED` with `error.meta.purpose`, a distinct
  wrong-purpose code, `403 CONTROLLED_OPERATION_TOTP_PROOF_EXPIRED`, and
  `400 CONTROLLED_OPERATION_TOTP_PROOF_INVALID` for partial or malformed metadata
  (`<repo>/docs/bulk/totp-proof-controlledops-contract.md:3-31`,
  `<repo>/app/ControlledOps/Context/ContentTrustedActorContextResolver.php:62-97`). Three of the codes come from the
  ControlledOps package (`cb456b1`, `<repo>/src/Enums/ErrorCode.php:21-23`);
  `CONTROLLED_OPERATION_TOTP_PROOF_INVALID` is a literal in `content`'s resolver. The bulk operations default to
  disabled (`<repo>/config/controlled_ops.php:49`). **Open, for the ControlledOps and `content` owners:** are
  the namespaced codes a sanctioned exception, or a deviation to converge under
  `22-failure-load-and-deprecation-contract.md`?
- `comment` (`f69d4a4`) documents a target flow and has no step-up guard
  (`<repo>/docs/contracts/comment/security/totp-proof-contract.md:7`). The row does not apply until a route
  adopts step-up.
- The kit (`e69fcc5`) answers `TOTP_STEP_UP_REQUIRED` with `meta.purpose` for an absent, wrong-purpose or
  expired proof (`<repo>/trustkit/require_totp.go:21-46`, `<repo>/errkit/constructors.go:135-137`). Its ingress
  parser answers `AUTH_CONTEXT_INVALID` for partial or non-integer metadata before the guard runs
  (`<repo>/trustkit/parse.go:187-198`). **Open, for the kit owner:** is `AUTH_CONTEXT_INVALID` for partial or
  non-integer metadata a sanctioned exception to `/alaa-trust-gateway-auth` `references/30-fail-closed-cases.md`
  ("TOTP step-up"), or a deviation to converge?
- `auth` (`caa45fed`) `<repo>/docs/ops/totp-step-up-mechanism.md:190-201,277` still calls the gateway the
  enforcement bridge and says that it matches `purpose` to the route. Gateway source compares `purpose` to
  nothing. **Open, for the `auth` owner:** correct that document.

One row was added on 2026-12-15, when the owner raised the waits inside one request. The tools were read at `alaa-go-chi`
v1.33.2, `alaa/cache-tags-laravel` v0.3.0, `comment-service` branch `feat/comment-type-lists-and-cache-tags` at `74b914a`
and the working trees of that day. Deployment was not checked.

| # | Rule | Owning file | Conforms | Does not conform |
|---|---|---|---|---|
| 23 | The waits inside one request and their seven rules | `22-failure-load-and-deprecation-contract.md` | rule 3 in the kit and rule 5 in deploy are checked; `gateway` (`main` `eeb91b1`): request deadline and `timeoutServerSeconds` 100 s, body wait 30 s, `wa/wa-api` 135 s, hard stop 150 s, drain grace 170 s with `preStop` 15 s, and rule 6 rendered as invariant I8; rule 4 is not rendered by the gateway; `alaa/cache-tags-laravel` v0.3.0: cache wait up to 10 s (default 5 s), three flush attempts, pause default 30 s, and rule 2 refused at boot; `comment` (`main` `a4eece4`): request budget 70 s, and boot refuses values that break rules 1 to 3 | kit: request budget 30 s, write timeout 35 s, `REDIS_CALL_TIMEOUT` maximum 10 s, and a flush repeats its three attempts for each 1000 keys, bounded only by the caller's context; `deploy` (`main` `a4fe488`): `PUBLIC_ROUTE_TIMEOUT` is an optional operator input, not derived from the hard stop (rule 7); `auth`, `content`, `news`, `entitlement-api`: handler budget 30 s; rules 1 and 2 are checked nowhere else |

Corrections to note, because the evidence did not support the first reading:
- #3: `entitlement-api` is keyset (`cursor` and `limit` reach the query services), but its survey shows
  responses wrapped only as `{"data":...}` by `writeData`; a `meta.next_cursor` field is not evidenced. It is
  keyset-conforming and cursor-field-unproven, not fully conforming.
- #4: `entitlement-api` retains `legacy_object_internal_id` in a migration column, which is schema residue,
  not a payload leak. Its survey states that a route deliberately returning a database integer is
  UNDETERMINED. Treat it as a survey question, not a confirmed violation.
- #9: the first survey left `comment` unproven because it catalogued metric label sets rather than names.
  *Second pass*: every name in `comment`'s `app/Support/Observability/MetricCatalog.php:18-125` begins
  `alaa_`, so `comment` conforms on the prefix. *Second pass*: `entitlement-platform` does **not** conform —
  `services/entitlement-api/internal/observability/metrics.go:93-196` registers fifteen `entitlement_*`
  names and the sidecar registers eight `authz_sidecar_*` names, none of them prefixed. 2026-10-09: the
  nineteen projection-worker metrics of `entitlement-api` (`internal/observability/projection_metrics.go`)
  are renamed to `alaa_entitlement_projection_*` on an unmerged local branch and registered in
  `24-metric-registry.md`; the fifteen `entitlement_*` names above stay non-conforming. Every name `alaa-go-chi` emits carries the
  prefix. `gateway` and `wa` metric names remain UNDETERMINED.
- #10: *second pass*: `comment` and `content` both emit an object keyed by check name **and** carry
  `required` inside each item — `comment/app/Support/Operations/OperationalStatusService.php:216-236` and
  `content/app/Support/Operations/OperationalStatusService.php:268-290` build every item as
  `{status, required, code, message}`. The ratified shape is therefore what the two Laravel services already
  ship, and Go services on `alaa-go-chi` emit the same object: `readykit/report.go` marshals `checks` as an object keyed by
  canonical check name with `status`, `required`, `code` and `message` per item. `auth`
  and `entitlement-api` list `checks` as a top-level key without evidencing its element type; both still
  need a one-line answer in the next pass.

## Per-service migration list

### `auth`

`auth` is the service every other service depends on for identity, and it is the furthest from the shared
response contract. Sequence it first: every consumer that has to special-case `auth` today writes that
special case into its own SDK, and each one is a second migration later.

1. **Adopt the error envelope.** Replace the Laravel validation body
   `{"message": ..., "errors": {...}}` and the bare `{"code": ..., "message": ...}` bodies with
   `{"error":{status,code,message,meta}}`; validation detail moves to `meta.errors`.
   Rule: `10-core-service-contract.md`. Evidence: `tests/Feature/ApiJsonErrorFormatTest.php:32-56`;
   `app/Http/Controllers/Api/Auth/AuthController.php:95-105`; `bootstrap/app.php:65-69`. This is the largest
   single item in the fleet and it is public-observable, so it runs the 90-day window in
   `22-failure-load-and-deprecation-contract.md`.
2. **Uppercase the lowercase codes.** `session_expired`, `too_many_attempts`, `account_blocked`, and
   `refresh_token_compromised` become UPPER_SNAKE; the `OTP_*`, `TOTP_*`, and `READINESS_*` families already
   comply. Rule: `10-core-service-contract.md`. Evidence: `app/Services/Auth/TokenService.php:41-45`;
   `app/Http/Controllers/Api/Auth/AuthController.php:101-153`.
3. **Make the code registry executable.** `docs/contracts/auth/errors/error-codes.json:1-7` is documentation
   that no test reads while codes are emitted inline across controllers and middleware. Add the test that
   fails when the two diverge. Rule: `10-core-service-contract.md`.
4. **Replace `per_page` offset pagination with keyset.** Admin catalog lists call Laravel `paginate(...)`
   with a validated `per_page`. `auth`'s own `AGENTS.md:8` already mandates keyset, and its survey records
   this as its own DRIFT. Rule: `25-end-to-end-flow-and-boundaries.md`. Evidence:
   `app/Http/Requests/Admin/AdminCatalogIndexRequest.php:21`; `app/Services/Admin/AdminCatalogService.php:39-65`.
5. **Stop emitting the internal user id from `ProfileResource`.** `id => $this->resource->publicUserId ?? $user->id`
   falls back to the table key, and three tests assert the numeric value. Under the 2026-07-25 snapshot's
   then-recorded actor exception, the gateway-projected numeric id was
   permitted in a field named `user_id`; the resource's own `id` was not permitted to be a table key.
   The 2026-10-21 policy amendment above supersedes that target rule; this paragraph preserves the old
   observed evidence only. Evidence:
   `app/Http/Resources/V3/ProfileResource.php:35-37`; `tests/Feature/AuthSuccessResponseContractTest.php:66-80`.
6. **Emit the UUIDv7 project id in events, logs, and cache keys.** The outbox envelope carries
   `"project_id": 42`, an internal integer, where `entitlement-api` carries a UUIDv7. A consumer cannot map
   that integer. Rule: `25-end-to-end-flow-and-boundaries.md`, `Canonical project_id form`, which now binds
   four surfaces with no exception. Evidence: `app/Services/Messaging/RabbitMqOutboxPublisher.php:62-75`;
   `tests/Feature/OutboxRelayCommandTest.php:71-84`.
7. **Rename the event envelope fields** to `message_id`, `message_type`, `message_version`,
   `producer_service`, `correlation_id`, `traceparent`, `aggregate_*`, `payload`. Today it emits `event_id`,
   `event_name`, `payload_version`, and `headers`. Rule: `20-operational-and-observability-contract.md`.
   Evidence: `app/Services/Messaging/RabbitMqOutboxPublisher.php:62-75`.
8. **Stop rewriting the routing key.** `str_replace('_','-', str_replace('.v','.version-', $eventName))` turns
   `auth.session.created.v1` into `auth.session.created.version-1`, which no code search finds. Publish with
   the routing key equal to `message_type`. The exchange `auth.events` already conforms. Rule:
   `20-operational-and-observability-contract.md`. Evidence:
   `app/Services/Messaging/RabbitMqOutboxPublisher.php:20-23,57-60`.
9. **Read `X-Access`.** `auth`'s own `docs/contracts/auth/permissions.md:5-24` documents the gateway
   projecting `prm` into `X-Access`, and the survey found no executable read anywhere in `app`, `config`,
   `routes`, or `tests`; admin routes authorize from Spatie role middleware instead, which the freeze in
   `28-backend-permission-authorization-and-role-freeze.md` forbids. Evidence: `routes/api.php:63-75`;
   `app/Providers/AuthServiceProvider.php:28-33`.
10. **Set an explicit prefetch** on every queue consumer, and **compute the ingress deadline** in
    `RequestObservabilityMiddleware`. Rules: `22-failure-load-and-deprecation-contract.md`.
11. **Reconcile the outbox exchange name.** *Second pass*: `config/outbox.php:6` defaults to `auth.events`,
    which conforms, while `.env.example:238` overrides it to `auth-profile.events`, which does not — a hyphen
    is not a segment separator and the two spellings are two namespaces for one service. Fix the env example
    and any deployment that copies it. Rule: `23-queue-and-exchange-registry.md`.
12. **Rename the internal job queue.** *Third pass (2026-10-20)*: SMS work now runs on the conforming lanes
    `auth.jobs.sms_otp`, `auth.jobs.sms_bulk` and `auth.jobs.sms_control` behind `auth.commands`
    (`app/Enums/SmsQueue.php:14-20`). The bare `sms` queue remains only for legacy Mediana jobs, which now fail
    with `MEDIANA_DELIVERY_DISABLED` (`runtime/service.runtime.env:129`), so two services declaring `sms` can
    still collide. Retire it with `worker-sms` once it is drained. Rule: `23-queue-and-exchange-registry.md`.
13. **Notification ownership and system campaign snapshot (2026-11-26).** Auth source at `b408df56`
    has a dedicated OTP worker (`deploy/service.yaml`), a manual campaign ledger and worker
    (`app/Services/Messaging/Sms/Campaign/`), and isolated local News commands
    (`app/Console/Commands/News/`). News source at `5a17488` has an isolated pilot relay
    (`cmd/news-publication-pilot/`). The shared Auth system campaign path is the target recorded in
    [the notification contract](27-notification-service-contract.md). These sources and the isolated
    pilot evidence establish neither shared activation nor production delivery.
14. **Register and align the metric names.** *Second pass*: `auth` emits thirteen platform families through
    `app/Support/Observability/MetricsRegistry.php:85-221` plus seven `alaa_auth_*` business families at
    `:230-236`, all correctly prefixed. Two gaps: it does not emit
    `alaa_auth_token_validation_failed_total`, which this contract named before the registry existed and
    which is now marked `reserved`; and it emits no `alaa_requests_deadline_exhausted_total`, which it owes
    once it implements the deadline. Rule: `24-metric-registry.md`.
15. **Confirm the Passport `api` guard is unreachable.** `config/auth.php:19-22` configures a Passport guard
    while every protected route uses `auth:trusted_gateway` (`routes/api.php:43`). A configured but unrouted
    token verifier is a second verification policy waiting to be wired up, against the single-verifier rule
    in `25-end-to-end-flow-and-boundaries.md`. Either prove no route resolves it and record that, or remove
    it. Token *issuance* stays with `auth` and is unaffected.

#### Auth System Campaign ingress evidence

- **Earlier isolated RabbitMQ proof (2026-11-26).** The Auth handoff in Beads `alaa-ro1ky.3` records a
  passing RabbitMQ 4.3.6 run. It ran on a dedicated vhost with two dedicated principals, a topology the
  owner removed on 2026-12-15. It proves the vhost-independent checks only: the actual News publisher
  delivered with a broker-validated identity, a mismatched `user_id` was observed, and counted failures
  reached the expected DLQ. Its routing results, including `NO_ROUTE` for the internal OTP key, held only
  on the removed topology. It proves nothing about the normal vhost, the `news` and `auth_app` grants, or the separate `auth.system_campaign.commands` exchange.
- **News publisher configuration (2026-11-27).** News commit `98dc25e` accepts a dedicated vhost and
  explicit `/%2F`. Local tests verified URL validation and vhost resolution through the AMQP driver.
  Shared-vhost broker routing and consumer operation remain unverified.
- **Shared deployment.** The registry records the intended topology on the normal vhost. The `news` and
  `auth_app` grants, Auth topology (including the
  `auth.system_campaign.commands` declaration and binding) and consumer job wiring, the News publish target
  change to that exchange, News runtime activation, and provider
  delivery remain pending. No shared broker or delivery evidence exists.

### `comment`

1. **Publish for real.** `OutboxPublisherInterface` is bound to `LogOutboxPublisher`, so the service
   publishes nothing to the broker while its README describes durable downstream delivery. Every consumer
   that believes it is subscribed to comment events is receiving silence. Rule:
   `20-operational-and-observability-contract.md`. Evidence: `app/Providers/AppServiceProvider.php:37-43`;
   `app/Outbox/LogOutboxPublisher.php:1-30`.
2. **Declare `comment.events` and bind consumers to it.** No exchange or routing-key configuration exists;
   `config/queue.php:82-109` carries only a queue name. Rule: `20-operational-and-observability-contract.md`.
3. **Move the n8n relay envelope onto the canonical field names.** It emits `event`, `version`,
   `aggregate_id` as an integer, `actor_id`, and `context`. Rule:
   `20-operational-and-observability-contract.md`. Evidence:
   `app/Listeners/CommentEvents/EventRelayToN8n.php:118-136`.
4. **Stop emitting numeric `user_id`, `flagged_by`, `resolved_by`, and the internal `project_id`** from
   resources. `comment`'s own contract already forbids it, and its survey records this as its own DRIFT.
   The 2026-07-25 survey applied its then-recorded actor exception only to `user_id` when the value was
   received in `X-User-Id`; it did not cover `flagged_by` or `resolved_by`. The 2026-10-21 policy amendment
   above supersedes that target rule; this paragraph preserves the old observed evidence only.
   Rule: `25-end-to-end-flow-and-boundaries.md`. Evidence: `app/Http/Resources/CommentResource.php:33-39`;
   `app/Http/Resources/ModerationFlagResource.php:31-41`; `docs/contracts/comment/api-reference.md:47-51`.
5. **Replace `per_page` page pagination with keyset.** Evidence:
   `app/Repositories/PostgresCommentRepository.php:48`; `app/Http/Requests/Comment/IndexCommentRequest.php:50-76`.
   Rule: `25-end-to-end-flow-and-boundaries.md`.
6. **Render a `5xx` body.** The renderers cover `ApiErrorException`, authorization, and validation; no
   unexpected-exception JSON renderer exists, so the generic `5xx` body is unproven. Add the renderer and a
   saved `5xx` example. Rule: `10-core-service-contract.md`. Evidence: `bootstrap/app.php:68-129`.
7. **Set prefetch**, and **compute the ingress deadline**. Rules:
   `22-failure-load-and-deprecation-contract.md`. Evidence: `config/queue.php:82-109`;
   `app/Http/Middleware/RequestObservabilityMiddleware.php:45-61`.
8. **Align the registered metric names.** Done, observed 2026-11-20: every name in
   `app/Support/Observability/MetricCatalog.php` is a registered canonical name. Rule: `24-metric-registry.md`.
9. **Rename the internal job queue.** *Second pass*: the queue is `events` (`config/queue.php:84`;
   `.env.example:128`), which is both a bare name and the same name `content` uses, so the two services
   collide on a shared vhost. It becomes `comment.jobs.outbox`. Rule:
   `23-queue-and-exchange-registry.md`.
10. **Keep the readiness shape.** *Second pass*: `app/Support/Operations/OperationalStatusService.php:216-236`
    already emits `checks` as an object keyed by name with `status`, `required`, `code`, and `message` in
    every item. That is the ratified shape; do not change it.

### `content`

1. **Add a paginator.** `content`'s `AGENTS.md:17-22` mandates keyset pagination, its course list returns a
   resource collection with no `paginate`, `simplePaginate`, or `cursorPaginate` call at all, and its tests
   mention `page` and `per_page`. This is the one service where the migration is additive rather than a
   replacement. Rule: `25-end-to-end-flow-and-boundaries.md`. Evidence:
   `app/Http/Controllers/Api/V2/CourseManagementController.php:23-35`;
   `tests/Feature/Api/V2/CourseListFilterTest.php:464-465`.
2. **Resolve `SectionResource`.** It emits `section_key` as the public `id`, and a saved Postman example
   shows a numeric `31`. Either `section_key` is a real public identifier, in which case document it and fix
   the example, or it is a table key, in which case it is a violation. Rule:
   `25-end-to-end-flow-and-boundaries.md`. Evidence: `app/Http/Resources/Api/V2/SectionResource.php:15-20`;
   `docs/postman/content.postman_collection.json:626-674`.
3. **Rename the event envelope fields.** It emits `event_id`, `event_name`, `event_version`, `producer`,
   `request_id`, `actor`, `resource:{type,id}`, and `data`; `request_id` becomes `correlation_id`, `data`
   becomes `payload`, `resource` becomes `aggregate_type`/`aggregate_id`, and `actor` moves into `payload`.
   Rule: `20-operational-and-observability-contract.md`. Evidence: `app/Models/OutboxEvent.php:60-77`.
4. **Rename the exchange from `events` to `content.events`.** The routing key already equals the event name
   and conforms as soon as the field is renamed to `message_type`. Rule:
   `23-queue-and-exchange-registry.md`. Evidence:
   `app/Support/Content/RabbitMqIntegrationEventPublisher.php:15-28`; `config/events.php:10-14`.
   *Second pass*: the same rename covers four bare internal job queues — `events`, `progress`,
   `controlled-ops`, and `default` (`.env.example:101,103,109,179`) become `content.jobs.outbox`,
   `content.jobs.progress`, `content.jobs.controlled_ops`, and `content.jobs.default`. Their message bodies
   stay as Laravel produces them.
5. **Publish a complete error-code registry.** The survey could not enumerate the ControlledOps codes from
   this repository, so no test can assert the set. Rule: `10-core-service-contract.md`. Evidence:
   `app/Providers/ControlledOpsServiceProvider.php:1-20`.
6. **Set prefetch**, and **compute the ingress deadline**. Rule:
   `22-failure-load-and-deprecation-contract.md`. Evidence: `config/queue.php:84-113`.
7. **Align the outbox metric names.** Done, observed 2026-11-20: the outbox families use the canonical names
   (`app/Support/Observability/MetricNames.php`). Rule: `24-metric-registry.md`.
8. Already conforming and worth keeping: the error envelope including the debug-off `SERVER_ERROR` body,
   the `alaa_*` metric prefix, the readiness envelope — which *second pass* confirms emits `required` inside
   each name-keyed item at `app/Support/Operations/OperationalStatusService.php:268-290` — and the
   trusted-header set.

### `entitlement-platform` (`entitlement-api`, `authz-sidecar`; `projector` retired)

*2026-11-01 (owner decisions D-AP-12, D-CT-6, D-AP-10 closure; the `entitlement-projector` repository is retired)*:
the `reflector` role inside `entitlement-api` consumes `projector.command.rule_projection.task.v1` and is the only
OpenFGA tuple writer. The receipt exchange and queues, `entitlement.projector.work` and `entitlement.reconciliation`
are removed. Items below that name `projector`, those queues or the receipt path are historical evidence, not open
work.

1. **Stop publishing to the default exchange.** `projector` publishes with exchange `""` and the queue name
   as routing key, which binds the producer to one consumer's queue name. Declare `entitlement.events` and
   bind consumers to it. Rule: `23-queue-and-exchange-registry.md`. Evidence:
   `services/projector/internal/runtime/amqp.go:100-107`; `services/entitlement-api/internal/mq/types.go:1-16`.
   *Second pass*: the five queue names themselves conform and are registered —
   `entitlement.projector.work`, `entitlement.reconciliation`, `notif.retrieve_users`, `notif.expand_users`,
   and `notif.recipient_chunks` (`internal/mq/types.go:16-20`), each with `.retry` and `.dlq`. The defect is
   the publish path, not the naming. `notif.recipient_chunks` has no wired consumer, which is an undrained
   durable queue and is recorded as such in the registry.
   *2026-10-10*: `projector`'s legacy runtime is retired and the rule projection uses registered command
   exchanges. The remaining default-exchange publishers are `entitlement-api`'s legacy outbox relay
   (`entitlement.projector.work`, removed at AP-6) and `entitlement.reconciliation`, which is deprecated and
   removed at AP-6 with its route by owner decision 2026-10-10. Correction, same day: the expansion-worker also
   publishes `notif.expand_users`, `notif.recipient_chunks`, and its retry and dead-letter legs through the
   default exchange, and `entitlement-api` declares `.retry` and `.dlq` only for its three managed queues,
   not for those two (`entitlement-api: internal/mq/topology.go:14-20`, `internal/mq/publisher.go:112-114`).
2. **Rename the event envelope fields** — `event_id`, `event_type`, `aggregate_version`, `schema_version`,
   `producer` become the canonical names; `aggregate_version` keeps its name and meaning. Rule:
   `20-operational-and-observability-contract.md`. Evidence:
   `services/entitlement-api/internal/outbox/events.go:20-45,187-195`.
3. **Emit `meta.next_cursor`.** The query path is keyset, but responses are wrapped only as `{"data":...}`;
   confirm the cursor field name and align it. Rule: `25-end-to-end-flow-and-boundaries.md`. Evidence:
   `services/entitlement-api/internal/httpserver/errors.go:117-123`;
   `services/entitlement-api/internal/httpserver/admin.go:416-420`.
4. **Answer the `legacy_object_internal_id` question.** Confirm no current route or DTO returns a database
   integer, then drop the legacy column or document why it stays. Rule:
   `25-end-to-end-flow-and-boundaries.md`. Evidence:
   `services/entitlement-api/migrations/000003_public_object_ids_and_structured_reasons.up.sql:1-14,84-95`.
5. **Prefix the metric names `alaa_` and publish the catalog.** *Second pass*: the names are no longer
   UNDETERMINED. `services/entitlement-api/internal/observability/metrics.go:93-196` registers fifteen
   `entitlement_*` families and the sidecar registers eight `authz_sidecar_*` families; none is prefixed, so
   this service moves from unproven to confirmed non-conforming on #9. The HTTP and MQ families rename onto
   the platform names in `24-metric-registry.md`; the genuinely service-owned ones take the `alaa_`
   prefix and are already registered there under their new names. One catalog file per service makes the
   next survey cheap. Rule: `24-metric-registry.md`.
   *2026-10-10*: four more unregistered `entitlement-api` collector gauges are now recorded as non-conforming,
   three without a mapped name; the outbox-publisher and expansion-worker roles expose no `/metrics`. The
   sidecar's eight `authz_sidecar_*` families stand, beside one conforming `alaa_http_requests_in_flight`.
   `entitlement-projector` emits only registered shared names. Evidence: each repository's
   `docs/handoffs/mesh-145d79be-registry-inventory.md`.
6. **Confirm the readiness `checks` element type** is an object keyed by check name. Rule:
   `10-core-service-contract.md`. Evidence: `services/entitlement-api/internal/health/service.go:30-44`.
7. **Compute the ingress deadline.** The `context.Context` plumbing already reaches every outbound call, so
   this service is one middleware away; nothing at ingress sets a deadline today. Rule:
   `22-failure-load-and-deprecation-contract.md`. Evidence:
   `services/entitlement-api/internal/config/config.go:189-192`.
8. Already conforming and worth keeping: the error envelope with `meta`, UPPER_SNAKE codes, prefetch `50` on
   both consumers, manual acknowledgement after handler success, publisher confirms, the `.retry`/`.dlq`
   topology, `Idempotency-Key` on write routes, and UUIDv7 public identifiers.
9. **Emit the shared event names** (*2026-10-10*). `entitlement-api` emits only `http.request.completed` and
   `http.request.failed`, `entitlement-projector` only `queue.publish.failed`, and `authz-sidecar` seven of
   the eleven. Rule and per-service gaps: `20-operational-and-observability-contract.md`, "Service-specific
   event names (authorization mesh)".
10. **Add the code registry and its test** (*2026-10-10*, `authz-sidecar` `ac89ce0`). The sidecar has no committed
    machine-readable registry file of its codes and no test that reads one, so `10-core-service-contract.md`
    (Error code registry and casing) is unmet. The names sit in Go constants
    (`internal/observability/cache_clear.go:11-21`, `internal/httpserver/envelope.go:16-17`,
    `internal/httpserver/clear.go:44-62`) and in the registries in `20-operational-and-observability-contract.md`
    and `24-metric-registry.md`. This is a sidecar-owned follow-up.
11. **Cap the encoded `X-Access` value** (*2026-10-10*). No reference publishes a maximum length;
    `22-failure-load-and-deprecation-contract.md` names none. The sidecar applies the permission-bitmap decoder's
    fallback of 1024 characters (`internal/authz/access.go:13`, `internal/authz/bitmap.go:42`), which the decoder
    documents as a fallback, not the contract value. The cap is undecided; the skill owner publishes it, then
    every service passes it to the decoder.

### `gateway`

1. **Uppercase every gateway-owned error code.** `unauthorized`, `not_found`, `rate_limit_exceeded`,
   `backend_unavailable`, `missing_token`, `disallowed_alg`, `invalid_signature`, `verify_error`,
   `missing_exp`, `expired`, `not_yet_valid`, `bad_issuer`, `bad_audience`, `missing_claim_<claim>`,
   `invalid_role_claim`, and the `authz_*` family become UPPER_SNAKE. This skill already names the gateway's
   authorization codes in UPPER_SNAKE — `22-failure-load-and-deprecation-contract.md` cites
   `AUTHZ_SERVICE_UNAVAILABLE` — and the gateway's own
   `docs/errors-events-observability.md:132-137` uses that spelling too, so the config is the outlier
   against both. Rule: `10-core-service-contract.md`. Evidence: `haproxy/errors/401.http:1-6`;
   `charts/gateway/templates/configmap.yaml:340-479`.
2. **Render an error envelope for backend responses that carry none.** `wa` returns empty `404`, `405`, and
   `503` bodies through the gateway. HAProxy can return a JSON body on those statuses for that backend, and
   this is the component that can. Rule: `10-core-service-contract.md`. Evidence:
   `charts/gateway/values.vk.yaml:132-158`; `docs/postman/wa.postman_collection.json:501-592`.
3. **Add a `504` errorfile.** Connect and server timeouts are configured with no `504` mapping, so a gateway
   timeout returns whatever HAProxy defaults to rather than the envelope. Rule:
   `10-core-service-contract.md`. Evidence: `charts/gateway/templates/configmap.yaml:114-127`.
4. **Originate the deadline header.** The question is now decided, not open: the gateway sets
   `X-Request-Deadline-Ms` on every forwarded request from `GATEWAY_REQUEST_DEADLINE_MS`, default `180000`,
   strips any client-supplied value, and is the only component permitted to originate it. It forwards no
   deadline today. This is the change that unblocks the deadline for the whole fleet, because a service can
   only decrement a value something gave it. Rule: `22-failure-load-and-deprecation-contract.md`. Evidence:
   `charts/gateway/values.yaml:221-225`; the edge timeouts it already owns are at `values.yaml:44-50`
   (`client 30s`, `server 30s`, `httpRequest 10s`, `httpKeepAlive 10s`), and the new deadline is a request
   budget layered above them, not a replacement for them.
5. Already conforming and worth keeping, and it is the fleet's single most valuable convergence: the gateway
   is the only component that verifies a JWT, it strips client-supplied trusted headers before routing, it
   projects the frozen claim-to-header map, it fails closed on authz-sidecar unavailability, and it emits
   `X-Request-Id` plus `traceparent` with `trace_id` as a first-class log field.

### `wa`

`wa` is a Vector pipeline, not an application runtime. Do not migrate it by pretending otherwise; migrate it
by naming the component that renders each surface.

1. **Get an error envelope in front of it.** Vector's `http_server` source returns a fixed `202` and cannot
   render error bodies, so the gateway renders `4xx`/`5xx` for `/wa/*`, and `wa`'s `AGENTS.md` records that
   the gateway owns it. Rule: `10-core-service-contract.md`, empty-body clause. Evidence:
   `vector/wa-vector.yaml:12-29`.
2. **Serve the probe paths or alias them explicitly.** `GET /health` on `8687` answers, and the gateway aliases
   `/wa/api/ready` to it; `wa` records the mapping (ownership record 2, decision 41, constitution 5.0.0). The
   chart readiness probe is `httpGet /health` when `service.exposeHealthPort` is true, the default; liveness and
   startup stay TCP on purpose. Gap: a `200` passes Vector's health body, which is not the readiness envelope.
   Rule: `10-core-service-contract.md`, frozen surfaces clause. Evidence:
   `<repo>/charts/wa/templates/deployment.yaml:86-113`, `<repo>/charts/wa/values.yaml:24`.
3. **Read and store `traceparent`.** `X-Request-Id` is stored; trace context is neither read nor stored, so a
   watch event cannot be joined to the request that produced it. Rule:
   `20-operational-and-observability-contract.md`. Evidence: `vector/wa-vector.yaml:44-48`;
   `clickhouse/ddl/001_init.sql:19-32`.
4. **Validate the identifier formats it documents.** Its contract says playback ids are UUIDv7 and event ids
   UUIDv4; the runtime string-coerces whatever arrives. Either validate in the remap or delete the claim.
   Rule: `25-end-to-end-flow-and-boundaries.md`. Evidence: `vector/wa-vector.yaml:175-187`.
5. **Publish its metric names.** Vector `internal_metrics` are routed to a console sink and no metric name is
   declared in the repository, so no dashboard can be written against it. Rule:
   `21-alaa-platform-observability-directive.md`. Evidence: `vector/wa-vector.yaml:341-348`.
6. `wa` makes no authorization decision, so the `X-Access` obligation does not apply to it. Record that in
   its `AGENTS.md`, per `28-backend-permission-authorization-and-role-freeze.md`.
7. *Second pass*: `wa` declares no exchange and no queue. It is a Vector pipeline writing to ClickHouse, so
   it owns no row in `23-queue-and-exchange-registry.md` and the registry obligation does not apply to it.
   Record that in its `AGENTS.md` too, so the next agent does not go looking for a broker that is absent by
   design rather than by omission.

### `alaa-go-chi` kit

The kit is not deployed, which makes it the highest-leverage repository in this list: every rule it gets
right is inherited by every Go service built on it, and every rule it gets wrong is inherited the same way.

1. **Always render `meta.next_cursor`, and add `meta.prev_cursor` beside it.** The Go field is a string
   with `omitempty`, so the last page omits the key while `CONTRACTS.md:72-73` documents `null`. The kit's
   own survey records this as its own drift; the contract resolves it in `CONTRACTS.md`'s favour. The
   amendment adds a second always-present key, `meta.prev_cursor`, `null` at the start of the collection, so
   the fix is one change to the envelope struct rather than two. Rule:
   `25-end-to-end-flow-and-boundaries.md`. Evidence: `httpkit/envelope.go:8-10`.
2. **Give the consumer abstraction a required prefetch parameter.** `ConsumerChannel` exposes only
   `Consume(ctx, queue)`, so no service built on it can bound its consumer even when it wants to, while the
   kit's own `AGENTS.md:15` requires bounded consumers. Rule:
   `22-failure-load-and-deprecation-contract.md`. Evidence: `mqkit/consumer.go:29-31,58-66`.
3. **Enforce the routing-key and exchange grammar in `mqkit/topology.go`.** The validator requires non-empty
   strings only, which is how four services reached four conventions. *Second pass*: `Topology`,
   `ExchangeDecl`, `QueueDecl`, and `DLQDecl` (`mqkit/topology.go:8-31`) already carry every field the
   grammar needs, so the change is validation logic, not new structure. Rule:
   `23-queue-and-exchange-registry.md`. Evidence: `mqkit/topology.go:73-127`.
4. **Extend `mqkit/envelope.go` with the event fields.** It already carries the command vocabulary
   (`message_id`, `message_type`, `message_version`, `occurred_at`, `producer_service`, `correlation_id`,
   `causation_id`, `idempotency_key`, `traceparent`, `payload`); domain events add `project_id`,
   `aggregate_type`, `aggregate_id`, and optional `aggregate_version`. Rule:
   `20-operational-and-observability-contract.md`. Evidence: `mqkit/envelope.go:16-33`.
5. **Resolve the `400`-versus-`422` validation status.** `CONTRACTS.md:10-21` documents `422` while
   `httpkit/bind.go` emits `400` and `errkit` permits both. One status per code, or the shared contract test
   proves nothing. Rule: `10-core-service-contract.md`. Evidence: `httpkit/bind.go:59-74`;
   `errkit/envelope.go:114-116`.
6. **Add an ingress deadline helper** that reads `X-Request-Deadline-Ms`, exposes the remainder on the
   request context, clamps outbound timeouts to it, and forwards the decremented value — so the rule ships
   once rather than per service. It must not add a kit env variable that sets or overrides the edge
   deadline: the kit's own decision register already settled that edge timeouts are gateway-owned and the
   kit's timeouts are the backend's handler budget
   (`docs/change-requests/2026-07-21-kit-bug-remediation-decision-register.md:102-104,955-960`), and the
   same principle governs the deadline. Rule: `22-failure-load-and-deprecation-contract.md`.
7. **Extend `contracttest` with the registered name sets.** `contracttest.AssertMetricNamesStable`
   (`contracttest/observability_contract.go:19-50`) already gathers from the live Prometheus registry and
   fails on an unexpected or missing family, which makes it the cheapest place in the fleet to enforce
   `24-metric-registry.md` for every Go service at once. The same package is where a queue-name assertion
   against `23-queue-and-exchange-registry.md` belongs. Rules: `24-metric-registry.md`,
   `23-queue-and-exchange-registry.md`.
8. Already conforming and worth keeping: the `alaa_` prefix on every kit-emitted metric name, `readykit`'s `checks` object keyed by check name with `required` per item, the error envelope and its pre-marshaled canonical `500`, the
   UPPER_SNAKE code set with `FinalizeKnownCodes` registration, keyset-only pagination, the trusted-header
   parse with fail-closed defaults, receipt-based consumer idempotency, and the `contracttest` package —
   which is the right mechanism for enforcing everything in this file, and is currently the only one in the
   fleet.

### `notification` (*second pass*, not in the original seven)

`notification` is the Laravel service that owns every cross-service command queue in the fleet, and the
original survey did not cover it. It was read on 2026-07-25 for the queue registry; no commit was pinned and
no full twelve-section survey was run, so nothing below is a conformance verdict outside the topology.

1. Already conforming and load-bearing for the whole fleet: the `notification.commands` direct exchange, the
   `notification.commands.dlx` dead-letter exchange, the four ingress queues, their routing keys, and their
   `.dlq` queues (`config/queue.php:136-230`). Every row is registered in
   `23-queue-and-exchange-registry.md` and every producer integrates against it.
2. **Rename the legacy internal queue.** `config/queue.php:80` still carries `sms` as the default
   `RABBITMQ_QUEUE` for the pre-migration `notifications.consume` path. It becomes `notification.jobs.sms`,
   for the same collision reason as `auth`'s. Rule: `23-queue-and-exchange-registry.md`.
3. **Everything else about this service is unsurveyed**: its error envelope, its identifiers, its readiness
   shape, its metric names, and its deadline behaviour were not examined. Do not read the absence of items
   here as conformance. A full survey pass is owed before it can appear in the index table above.

### `notif` (*second pass*, the Go successor, not live)

`notif` is the Go service intended to replace `notification` once the `alaa-go-chi` kit stabilises. It is a
scaffold: its own `docs/BIG_PICTURE.md` marks domain behaviour, storage, queues, and route families as
unconfirmed until implemented, and no Go file in the repository declares a queue.

1. **It consumes nothing today.** Every `notif` row in `23-queue-and-exchange-registry.md` is `planned` and
   is evidence of a committed design document, not of a running consumer. Do not publish to a `notif` queue,
   and do not record `notif` as the owner of a family `notification` still serves.
2. **The migration is family-by-family, not service-by-service.** `notif` binds its own queues to the
   existing `notification.commands` exchange and shadow-processes one family at a time, comparing receipts
   against `notification` before each cutover, in risk order: `user_projection.upsert.v1` first,
   `sms.send_message.v1` second, `sms.send_pattern.v1` last. Producers change nothing throughout
   (`notif-service-go-architecture.md:255-262`).
3. **`notification.command.notification.store.v1` does not migrate.** It stays on `notification`, frozen
   except for security fixes, until the in-app inbox finds its own service
   (`notif-service-go-architecture.md:153-158`).
4. Because it is built on the kit, every kit item above is inherited by `notif` on its first day. The kit
   items are therefore the cheapest place to fix `notif`'s conformance, and fixing them in `notif` instead
   leaves the next kit-built service non-conforming again.

## Changes observed 2026-11-20

Source reading only, from a review of every rule file against local `main` of each repository. Each row names
the owning rule file; that file wins. Rows above this section that these contradict are superseded by them.

| Component | State | Rule | Evidence |
|---|---|---|---|
| `auth` | Now conforms: emits `alaa_requests_deadline_exhausted_total`; publishes the UUIDv7 `project_id` in events; its four broker names are registered and declared by its own topology job. | `24-metric-registry.md`, `25-end-to-end-flow-and-boundaries.md`, `23-queue-and-exchange-registry.md` | `auth: app/Support/Observability/MetricsRegistry.php`, `app/Services/Outbox/PublicEventEnvelopeValidator.php`, `deploy/service.yaml` |
| `comment` | Now conforms: canonical metric names; the deadline counter is emitted. Still not conforming: the internal queue name `comment-events`. | `24-metric-registry.md`, `23-queue-and-exchange-registry.md` | `comment-service: app/Support/Observability/MetricCatalog.php`, `app/Support/Http/OutboundDeadlineGuard.php`, `.env.example` |
| `content` | Now conforms: canonical outbox metric names. Still not conforming: queue names `content-events`, `progress`, `controlled-ops`, `ratings`; `TrustedActorContext` types `userId` as an integer. | `24-metric-registry.md`, `23-queue-and-exchange-registry.md`, `50-laravel-copy-baselines.md` | `content: app/Support/Observability/MetricNames.php`, `config/ratings.php`, `.env.example` |
| `entitlement-api` | The legacy outbox metrics are removed with the relay. Still not conforming: the remaining `entitlement_*` and `authz_sidecar_*` metric names. Conforms: `entitlement.events` is published and declared by its own job. | `24-metric-registry.md`, `23-queue-and-exchange-registry.md` | `entitlement-api: internal/observability/metrics_outbox_removed_test.go`, `internal/mq/events.go` |
| `gateway` | Now conforms: originates `X-Request-Deadline-Ms` with per-route budgets; emits the TOTP proof counter. Not conforming: the `vod_set_page` and `vod_watch_content` route groups capture no parent ids, so the sidecar refuses them with `400 AUTHZ_OBJECT_ID_INVALID`. Its TLS listener switch (`GATEWAY_TLS_ENABLED`) and its five token-derived headers are part of the contract since 2026-11-20. Owed before the release: a survey of which service reads which of those five headers. | `22-failure-load-and-deprecation-contract.md`, `26-request-time-authorization-openfga/20-gateway-route-and-object-id.md`, `30-trusted-ingress-and-laravel-contract.md`, `25-end-to-end-flow-and-boundaries.md` | `gateway: charts/gateway/values.yaml`, `observability/vector/gateway-vector.yaml` |
| `wa` | Conforms: `wa-api` consumes a generated permission map; the projection queues, the dead-letter exchange and both broker users are declared by its own job; its metric families are registered; the report cache key and its ACL user are registered. | `35-permission-catalog-and-service-configs.md`, `23-queue-and-exchange-registry.md`, `24-metric-registry.md`, `29-redis-key-registry.md` | `wa: wa-api/internal/authz/permissions_gen.go`, `wa-api/internal/infrastructure/brokertopology/model.go`, `wa-api/internal/infrastructure/httpapi/reportcache.go` |
| Redis ACL users | Only `wa-api` has a per-service ACL user; every other service signs in with the shared credentials. | `29-redis-key-registry.md` | `deploy: docker-compose-dev-only-infra.yaml` |
| Shared Redis startup form | Not conforming: deploy's file adds the `wa_api` ACL user; the `service-runtime-kit` shared-infra template and the `alaa-go-chi` scaffold do not, so a recreate from either drops it. Tracked as Beads `alaa-h5ft8`. | `15-deployment-and-runtime-contract.md` | `service-runtime-kit: templates/generated/docker/shared-infra.dev.yml`; `deploy: docker-compose-dev-only-infra.yaml` |
| `alaa-go-chi` kit pool defaults | Not conforming: the kit defaults to `PG_MAX_CONNS` 20 and `PG_ACQUIRE_TIMEOUT` 1000 ms; the rule is env-controlled defaults of 25 connections and, on a direct connection, a 10000 ms acquire wait. Tracked by the go-chi issue the coordinator is filing. | `22-failure-load-and-deprecation-contract.md` | `alaa-go-chi: configkit/keys.go` |
| Authorization hop timeouts | The rule now states the running values. Not conforming: the gateway hop is a chart value with no per-environment env input yet. | `22-failure-load-and-deprecation-contract.md` | `gateway: charts/gateway/values.yaml`; `authz-sidecar: internal/config/config.go` |
| `auth` attempt limiters | Now conforms to the no-IP rule for OTP request, OTP verify, per-mobile SMS and refresh: the keys carry a mobile or token fingerprint, never the client IP (supersedes the `auth` row under *No rate limit keyed on client IP*). Still not conforming: the fingerprint is an unkeyed truncated SHA-256; no `<env>` segment; the failed-TOTP limiter still keys on a client-IP hash. | `22-failure-load-and-deprecation-contract.md`, `29-redis-key-registry.md` | `auth: app/Support/Auth/OtpRateLimitKeys.php`, `app/Support/Auth/TotpAttemptLimiter.php` |
| Ingress shed answer | `authz-sidecar` answers `503 REQUEST_SHED` with `Retry-After: 1`. `entitlement-api` logs `request.shed` with code `REQUEST_SHED` but answers `503 DEPENDENCY_UNAVAILABLE` with `meta.reason: overloaded` and `Retry-After`: not conforming in the response code. The `alaa-go-chi` kit has no shed response. | `22-failure-load-and-deprecation-contract.md` | `authz-sidecar: internal/decision/decision_cache.go`; `entitlement-api: internal/httpserver/server.go` (`writeOverloaded`) |
| `Idempotency-Key` receivers | Not conforming: `comment-service` reads no key on any public endpoint and does not reject one; `entitlement-api` treats an absent key as no idempotency. `auth` reads the key only on admin SMS campaigns. `content` and `notification`: no reader found under `app/`. | `22-failure-load-and-deprecation-contract.md` | `comment-service: docs/contracts/comment/idempotency.md`; `entitlement-api: internal/httpserver/admin.go` (`buildHTTPIdempotency`); `auth: app/Services/Messaging/Sms/Campaign/SmsIdempotencyService.php` |
| Explicit consumer prefetch | Conforms: `auth` and `content` set `prefetch_count` 1; the `alaa-go-chi` consumer refuses a missing prefetch. Unverified: `comment-service` and `notification` set none in `config/queue.php` or `app/`. | `22-failure-load-and-deprecation-contract.md` | `auth: config/queue.php`; `content: config/queue.php`; `alaa-go-chi: mqkit/consumer.go` |
| Outbound transport names | The rule now states the shared unprefixed Redis and RabbitMQ names. `auth`, `content` and `notification` declare no `*_TRANSPORT` input in `deploy/service.yaml`; `comment-service` declares only its public-root-count Redis transport. | `15-deployment-and-runtime-contract.md` | `deploy: values/derived-inputs.yaml`; each service's `deploy/service.yaml` |
| `client` | Conforms to the consumption rule as amended on 2026-11-20: app code imports each `@alaa/*` SDK through its public entry or a documented subpath. | `60-frontend-sdk-consumption-contract.md` | `client: docs/consuming-packages-during-migration.md`, `packages/AGENTS.md` |

## Grantable capabilities (observed 2026-11-20)

The Entitlement, WA and client source findings were refreshed on 2026-11-22. The live acceptance record below comes from Beads. The rules are owned by [Add a grantable capability](26-request-time-authorization-openfga/65-add-a-grant-capability.md) and [Effective access and learner home](26-request-time-authorization-openfga/15-effective-access-and-learner-home.md).

| Component | State | Evidence |
|---|---|---|
| `authz-openfga` | Conforms. `grant_preview` and the viewing relations exist on `project`, `course`, `set` and `content`, with inheritance from the parent and from `project`; preview has no deny relation. | `authz-openfga: platform/openfga/model.fga` |
| `entitlement-api` | Source conforms. The capability/effect registry and `project` target landed in 0.11.0 (`bd0257b`). Contract 0.12.0 adds recorded ancestor IDs to effective targets. Commit `f095938` adds the Milestone 1 country principal to self effective access when the gateway supplies at least one positive verified location ID. | `entitlement-api: internal/grantcapability/`, `docs/contracts/entitlement-api/openapi.yaml`, `internal/domain/subjectcontext/context.go` |
| `authz-sidecar`, `gateway` | Conform. The course and set pages check `can_preview`; watching checks `can_view`. | `authz-sidecar: docs/authz-sidecar-contract/10-route-matrix.md` |
| `wa` | Source conforms. Pack 1.13.0 counts project-wide Viewing in access metrics with Viewing Deny precedence. Preview contributes no Viewing access. | `wa: docs/contracts/wa/compatibility/current-client-compatibility.md` |
| `client` | Source conforms. D69 Preview is implemented. D70 shelved the project target and added the country recipient. D71 shows partial access in the home learning path. | `client: docs/design/reports-target/decisions.md` (`fe482515`, `1328918b`, `0acbd9b8`) |
| D70 live acceptance | Passed on local dev on 2026-11-22 with Entitlement `f095938` and Client `eee00fbe`. One `country:1` Viewing Allow grant made the course appear in My Courses for the located synthetic learner, and playback advanced. The unlocated synthetic account (also a project admin) had no Viewing access and its playback request remained HTTP 403. Exact revoke returned HTTP 200. | Closed Beads `alaa-rpza4` and `alaa-ys1ff`; Client evidence `.playwright-mcp/alaa-rpza4/acceptance-fixed-f095938.txt` |

## What the surveys could not determine

Ask these in the next pass; each one blocked a conformance verdict above.

- Exact metric names for `gateway` and `wa`. Only generated exporter names and a console-sink Vector
  pipeline were visible. Ask for the metric-name constant file itself, or for a captured `/metrics` scrape.
  *Resolved by the second pass*: `comment`'s names (all `alaa_`-prefixed) and `entitlement-platform`'s names
  (fifteen `entitlement_*`, eight `authz_sidecar_*`, none prefixed) are now recorded above.
- The readiness `checks` element type for `auth` and `entitlement-api`. Ask for one literal ready fixture and
  one literal not-ready fixture per service, not a field list.
- `entitlement-api`'s list-response cursor field name.
- Whether any current `entitlement-api` route or DTO returns a database integer.
- The generic `5xx` body for `comment`, and the response charset for `comment` and `content`, both of which
  the surveys marked undeterminable without running the service. Ask for a rendered response captured in a
  test rather than read from code.
- `content`'s complete ControlledOps error-code set, which lives outside the repository.
- Whether `content`'s `section_key` is an intentional public key or a table key.
- Queue worker count and prefetch for `auth`, which were UNDETERMINED from executable config; the answer may
  live in a deployment repository rather than the service repository, and if so the next survey should say
  which repository owns each runtime bound.
- Whether any service other than `entitlement-api` accepts `Idempotency-Key` on a write route. Only
  `entitlement-api` was confirmed to accept it; `auth`, `comment`, and `gateway` confirmed absence; `content`
  accepts a body-level `idempotency_key` instead, which is a different mechanism and needs a decision.
- A real emitted log line from any service. Every survey returned the field list from code and marked the
  rendered line UNDETERMINED, so the fleet has never actually compared two log lines side by side. The
  amendments make this more urgent, not less: the `project_id` log-field form cannot be checked from a field
  list, only from a rendered line.
- Whether any service builds a cache, lock, or rate-limit key from an internal numeric project id. The
  surveys looked at payloads and events, not at key construction, so the cache-key half of
  `Canonical project_id form` is unproven everywhere.
- Whether any service emits a stable `meta` key set per error `code`. No repository holds a per-code error
  fixture, so rule #13 is unproven for every service rather than failed by any of them.
- A full twelve-section survey of `notification` and `notif`. The second pass read their topology only.

D68 adds the gateway denial class to the meta rule. Do not infer runtime adoption from contract registration.
