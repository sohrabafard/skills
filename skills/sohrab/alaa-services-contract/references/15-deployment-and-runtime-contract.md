# Deployment and Runtime Contract

Use this file when the task touches how an Ala service is deployed, discovered, bootstrapped, or supplied with runtime infrastructure.

This file is Ala-specific and normative. Before creating or choosing a shared image, chart, CI include, generator, hook pack, or shared script, read `16-infrastructure-services-and-delivery-artifacts.md` first; it owns the registry of what already exists. Use `$alaa-docker-production` for generic Docker engineering details, `$alaa-k8s-helm` for chart and manifest mechanics, and `$caas-arvan-kuber` for Arvan CaaS platform facts.

## Ownership split

Rules:
- the environment class (`dev`, `production`, ...) comes only from the service's environment env (`APP_ENV`), never from the runtime mode; every supported mode can run every environment class and must satisfy the same service contract; an unset or empty `APP_ENV` means `production` in every service binary (fail-closed), so development and tests set it explicitly
- every outbound connection to a dependency (PostgreSQL, Redis, RabbitMQ, the OpenFGA engine, OTLP, Sentry and similar) selects its transport by env in every environment. The shared Redis and RabbitMQ use the fleet-wide unprefixed `REDIS_TRANSPORT` and `RABBITMQ_TRANSPORT` (`plain` or `tls-verified`, default `plain`; `tls-unverified` is not offered because the Laravel Redis connection cannot skip verification): a Laravel service reads both directly, and a Go service follows them through `<SERVICE_PREFIX>_REDIS_TRANSPORT` and `<SERVICE_PREFIX>_RABBITMQ_TRANSPORT` when its contract declares those inputs (`deploy: values/derived-inputs.yaml`). Every other dependency of a Go service uses `<SERVICE_PREFIX>_<DEPENDENCY>_TRANSPORT` = `plain`, `tls-unverified` (self-signed accepted) or `tls-verified`, with an optional `<SERVICE_PREFIX>_<DEPENDENCY>_TLS_CA_FILE`; unset derives from the URL scheme and a contradicting scheme is refused. ClickHouse names are below. A plain or tls-unverified connection is a legitimate configuration and is never reported as a warning in logs or readiness. Inbound listeners and service-to-service caller identity are out of this rule until the gateway mTLS decision
- release Kubernetes/OpenShift only from the `deploy` repository; the current Kubernetes target is one offline OpenShift namespace
- Docker Compose and Docker Swarm are supported Ala runtime modes (`16-infrastructure-services-and-delivery-artifacts.md` names each delivery step's owner)
- load `$alaa-k8s-helm` for Helm, values layering, OCI chart delivery, and rollout mechanics, `$alaa-gitlab-ci-cd` for pipeline mechanics, and `$caas-arvan-kuber` for a fact that differs on Arvan CaaS
- load `$alaa-docker-production` for Dockerfile hardening, runtime-user rules, Compose and Swarm delivery mechanics, and registry-plumbing details
- do not duplicate Kubernetes implementation detail in this file when the concern is already owned by `$alaa-k8s-helm` or `$caas-arvan-kuber`

## gRPC in the current development release

- Run first-party Ala services without gRPC in every supported runtime mode. Disable outbound gRPC calls.
  Start no gRPC-only listener and dispatch no requests to gRPC handlers on shared listeners. Verify these
  conditions and normal service operation without gRPC.
- Retain existing gRPC implementations for a future release. Keep their runtime activation deferred
  until the user explicitly approves it. Follow `22-failure-load-and-deprecation-contract.md` if disabling
  a surface affects an existing live consumer.
- Off-the-shelf infrastructure tools such as HAProxy, Vector, and ClickHouse may communicate with
  one another over gRPC. Keep WA's bundled Vector API enabled for HTTP health checks and its native
  gRPC tooling. Existing network and access controls still apply. If a component falls outside this
  allowance and cannot disable gRPC independently of required behavior, report the coupling and wait
  for a separate user decision before changing that component.

## Deploy-time environment contract

Rules:
- Services MUST declare supported runtime settings in image-bound `runtimeConfiguration`, referencing existing bindings and exact consumers/modes. Record type/range, sensitivity, authority, default owner, empty semantics and apply policy. Identify build-only settings explicitly.
- Declare every kit or package setting that an operator may need to tune as an optional release input (owner, 2026-12-15). Never leave it an undeclared kit default: deploy must change it through GitLab CI/CD without an image rebuild. In `deploy/service.yaml`, give it an optional `releaseInputs` entry whose `targetEnv` is the env the code reads. Give it a `runtimeConfiguration` entry that states the allowed range, with a `defaultSource` of kind `code` or `contract` and the reference of the default. Unset keeps the default. The service refuses an out-of-range value at boot. Never declare a derived value as a release input (*Hard contract rule* in `SKILL.md`). Example: `deploy/service.yaml` of the `wa` repository at commit `8be7856`, `WA_REDIS_CACHE_TIMEOUT` and `WA_REDIS_CACHE_FAILURE_BACKOFF`.
- Deploy MUST validate admitted inputs before effects and deliver them to their declared destinations. Each input has one writer; env readability grants no override of derived/reserved authority. Keep diagnostics value-free.
- Explicit operator values override the owning default; unset preserves it. Metadata MUST NOT create defaults or invent required/Secret values. Main backend logging defaults to `info`.
- Distinguish unset, empty (`omit|value|reject`) and explicit clear; preserve `false` and `0`. Reset requires removing the effective CI override and fresh Prepare/deployment, without inheriting the previous release override.
- Declared backend booleans use `true|false`; sampling inputs use decimal `[0,1]`; empty rejects. Preserve declared Client/Secret empty semantics. Domain-specific values and parser behaviour remain with their existing owners.
- Sensitivity and override authority are independent. Browser runtime configuration is explicitly public; Secret delivery follows the [Secret and key material contract](#secret-and-key-material-contract).
- Supported value changes reuse the image; startup settings require recreation/rollout. New capabilities or image-bound declarations may require rebuilding. Adopt compatible readers/tools before publishing declarations; [delivery-artifact ownership](16-infrastructure-services-and-delivery-artifacts.md) remains unchanged.

## GitLab CI/CD baseline contract

Milestone 1 exception (scope and end condition: `16-infrastructure-services-and-delivery-artifacts.md`, "Runner shapes and the CI job image"): while that scope holds, a missing, unwired, or unrun `service-ci-kit` pipeline is not a deviation, and an agent adds, automates, or converges no CI unless the user requests it. A kit-managed `<repo>/scripts/manual-release.sh` copy is not copied shared CI logic. The rules below stay the baseline, and any CI change made still follows them.

Rules:
- for every Ala service image, default to the shared `service-ci-kit` project for GitLab CI/CD: Laravel and PHP services include its PHP pipeline, other services its stack-neutral contract-and-handoff include (`16-infrastructure-services-and-delivery-artifacts.md` names both)
- keep `.gitlab-ci.yml` as a thin include-based wrapper and pin the kit only through the include `ref:`; do not set `SERVICE_CI_KIT_REF` in a wrapper
- keep shared CI logic in `service-ci-kit`; do not copy shared `ci/scripts/*` trees or local semantic-release helper trees into service repositories
- keep only these CI inputs in the app repo: `.gitlab-ci.yml`, `.releaserc.json`, `deploy/service.yaml`, and a `Dockerfile` (with a `runtime` target for the PHP pipeline); a service repository holds no releasable chart, release values, deploy job, or cluster credential, because deployment lives only in the `deploy` repository (the gateway's render-only `charts/gateway` is image content)
- when shared CI behavior must change, update `service-ci-kit` first, release a new kit tag, and then bump the include `ref:` in service repositories
- for the kit change procedure, regenerating `<repo>/scripts/manual-release.*`, and updating every consumer after a kit release, follow `service-runtime-kit-governance` `references/ci-kit-governance.md`
- load `$alaa-gitlab-ci-cd` for GitLab authoring, validation, and debugging, but keep the Ala fleet policy in this skill instead of moving it into the generic GitLab skill
- if a repository cannot use `service-ci-kit`, report the blocker explicitly instead of silently reintroducing a repo-owned pipeline

## Required deployment modes

Normalized Ala deployment modes:

| Mode                 | Status in the Ala contract | Primary use                                                    |
|----------------------|----------------------------|----------------------------------------------------------------|
| Kubernetes/OpenShift | supported Ala runtime mode | release from `deploy` with the image-embedded service contract |
| Docker Compose       | supported Ala runtime mode | single host or one VM scale unit                               |
| Docker Swarm         | supported Ala runtime mode | multi-node Docker runtime                                      |

The mode is a delivery choice; `APP_ENV` alone sets the environment class. Which project owns each delivery
step lives in `16-infrastructure-services-and-delivery-artifacts.md`.

Rules:
- new or refactored Ala services must ship `deploy/service.yaml` for the Kubernetes/OpenShift path and document both Docker paths, Compose and Swarm
- when a repository cannot support one of the Docker modes yet, report the blocker explicitly instead of silently omitting the mode
- prefer one wrapper entrypoint such as `scripts/docker/up-local.sh <compose|swarm>` or `dev|compose|swarm|prod` aliases when a repo exposes both modes
- keep mode names explicit in docs, scripts, and examples

## Infrastructure lifecycle and evidence contract

Apply fleet infrastructure policy to PostgreSQL, Redis, RabbitMQ, and ClickHouse. Preserve product-specific provisioning and recovery rules; similar lifecycles do not make commands or topology interchangeable.

Credentials, local bootstrap, and operator modes follow one pattern for every infrastructure product, including a new one (owner, 2026-11-15). The pattern is:
- Deploy's renderer generates each service-account password into the operator `infra.env`, as it does `*_DB_PASSWORD`; the password is never an operator `services.env` input.
- Deploy `scripts/up-infra-local.sh` creates or re-syncs the accounts that need the product's admin account: each service's schema or topology login, and any login whose grants a service must not hold over itself. A service's own schema or topology job then creates that service's runtime reader and writer accounts through its schema login, never through the admin account. For ClickHouse today: deploy creates `wa_ddl`, `wa_refresh`, `wa_mv_definer` and, on the local stack only, `wa_test`; the `wa` schema job creates `wa_ingest`, `wa_api_ro` and `wa_projection` through `wa_ddl`.
- Deploy's first-deployment guide gives each product the same three modes: local admin, employer admin, and password only.
- TLS uses the shared certificate collection and `INFRA_CA_BUNDLE`.

Implement a new product, or a deviating one, from the existing PostgreSQL and RabbitMQ implementation instead of asking the user.

### Resolve three independent choices

Record infrastructure source (`shared` or `external`), delivery path (local Docker, central Compose, Swarm, or Kubernetes/OpenShift), and dependency topology separately. None implies another. Local Docker covers local Compose and local Swarm; apply the Swarm verification below as an additional check. The sections below define canonical Docker names, ports, and reuse rules; they do not prove live endpoints. Environment values belong to the target operator. Read current owner configuration before asking the user for technical facts.

| Path | Infrastructure boundary |
|---|---|
| Local Docker, shared | Use the canonical shared identity and its authorized bootstrap owner under the reuse-or-fail-fast rules below. A documented alias does not prove a server or bootstrap implementation exists. |
| Local Docker, external | Connect to the explicit server. Provision service-owned objects only when enabled; do not create shared infrastructure. |
| Central Compose | Treat database, broker, Redis, and cache servers as external inputs. A dependency declaration configures delivery integration; it neither creates a server nor supplies missing connection values. Do not use a service-local Compose file as the central deployment model. Follow the existing [Docker Compose VM scale unit](#docker-compose-vm-scale-unit) section. |
| Kubernetes/OpenShift | Treat infrastructure and pre-existing Secrets as external to the application release, even when infrastructure is in-cluster. Follow the product-specific provisioning split below; an application release does not create a database server. |
| Swarm | Verify the service and runtime owner's actual artifacts. Local Swarm support proves neither central delivery support nor production acceptance. |

The infrastructure operator owns server version, listeners, topology, capacity, persistence, and recovery. The service owns its schema, migration, and data contract. Deploy owns job ordering and release evidence. Follow the provisioning and credential split below; service ownership does not imply automatic creation in every environment. Use a ClickHouse schema identity with the privileges required by its assigned operations. If the target contract permits operator-precreated users and grants, record that path and verify its result; do not infer access-management permission from runtime access or waive a consumer job gate. For Redis ACL provisioning, TLS and memory-policy ownership, read `29-redis-key-registry.md`.

For WA ClickHouse, read the service's ratified engine RFC before selecting engines. Support both `single-node` and `replicated`; the environment declares the mode without a default or fallback, and discovery only cross-checks it. An environment change does not authorize conversion of populated tables. /clickhouse-performance-schema-ops owns engine, merge identity, pruning, and rebuild proof.

### Delivery, transport, and recovery

Use the outbound transport contract at the start of this file. Route caller identity and internal mTLS status to `25-end-to-end-flow-and-boundaries.md`; database transport and gateway ingress are separate boundaries.

ClickHouse location is fleet-wide (owner, 2026-11-14): `CLICKHOUSE_HOST`, `CLICKHOUSE_PORT` (native), `CLICKHOUSE_HTTP_PORT` and `CLICKHOUSE_TRANSPORT` (`plain`, `tls-verified` or `tls-unverified`). These are the operator inputs; a contract that declares `<SERVICE_PREFIX>_CLICKHOUSE_HOST`, `_PORT`, `_HTTP_PORT` or `_TRANSPORT` receives the fleet value when its own is unset. Unset `CLICKHOUSE_TRANSPORT` means `plain`, the kit's default, not a scheme-derived value. Deploy's operator inputs own these four names (`deploy: values/derived-inputs.yaml`). Each service derives its own address inputs from them through deploy `sharedInputs`; a service on the `alaa-go-chi` kit receives them as the kit keys `CLICKHOUSE_ADDR` and `CLICKHOUSE_TRANSPORT`. Production prefers `tls-verified` with the self-signed infra CA in `INFRA_CA_BUNDLE`.

Before relying on CA injection or a schema job, verify current implementation and adoption for the selected delivery path. In central Compose, use deploy-owned `INFRA_EXTRA_HOSTS` and `INFRA_CA_BUNDLE` when needed. Accept collected certificates only after the operator verifies their fingerprints; never turn network retrieval into automatic trust. One scoped exception, local development only (owner, 2026-11-18): when `RUNTIME_INFRA_CA_BUNDLE` is unset or names no file, the runtime kit's `up-local` takes the Sentry host certificate from the service's DSN on first use and trusts it for that local stack, so a missing certificate never stops local bring-up. It applies to no shared, employer or production path. Follow deploy `<repo>/docs/delivery-topology/80-trust-and-versioning.md`. Compose support does not prove Kubernetes support.

Complete required provisioning and schema jobs before dependent workloads. Follow deploy's current job and evidence contract; unknown success history does not permit skipping a required job. Job failure stops dependent delivery. Preserve the broker topology modes and verification contract in `23-queue-and-exchange-registry.md`. A schema job provisions objects, not infrastructure servers. Read deploy `<repo>/docs/service-contract/25-clickhouse-delivery.md` for ClickHouse job scheduling and evidence identity; a direct Helm upgrade does not establish the release script's schema evidence gate.

Preserve existing data and accounts on repeat startup. Configuration changes do not prove credential rotation. Persistent volumes do not prove backups; application rollback does not reverse schema, seeds, or credentials. Read the target owner's recovery procedure before reset, rebuild, or cutover. A process restart policy does not prove restart on unhealthy status. Verify health, readiness, and recovery separately. Protect backups containing secret material under the secret contract below.

### Resolve missing evidence at its owner

Separate policy, source capability, local validation, and deployed observations. Inspect the current owner for version/image identity, endpoints, transport, grants, effective settings, protected data, and replay coverage. Missing target access blocks the corresponding live claim, not independent source work. Ask the user only about an unresolved requirement or authority, such as acceptable data loss or an ingestion pause, when the planned action needs it. Preserve data until resolved. Never infer an empty current database from the historical identity-migration exception.

Keep dated implementation gaps and proof limits in `95-fleet-conformance.md`; they neither waive gates nor redefine this contract. Existing service-specific retention, acceptance, and release authority remain in force.

## PostgreSQL version baseline

PostgreSQL 18.3 is the minimum supported server for Ala PostgreSQL-backed services. Keep fleet deployments and
generated defaults on PostgreSQL 18.3 or a later 18.x patch until the owner approves a major upgrade. Verify the
18.3 floor when changing drivers, migrations, or SQL. PostgreSQL 19 compatibility checks may supplement the
required 18.x checks. Owner decision recorded on 2026-11-27.

## PostgreSQL source modes

Rules:
- choose the PostgreSQL source mode explicitly; do not auto-switch based on discovery
- keep the app runtime tuple explicit and stable: `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME`, `DB_PASSWORD`
- keep bootstrap or admin connectivity separate from the app runtime tuple
- shared-mode bootstrap and external-mode provisioning must never be treated as permission to create a second runtime Postgres

### Mode 1 - Shared Ala Postgres

This mode uses the canonical Ala shared infra and canonical names.

Rules:
- when shared mode is selected, the service must target the canonical shared infra identity and canonical Postgres endpoint for that environment
- if the canonical shared infra already exists, the service must reuse it
- if the canonical shared infra already exists, the service must not create another Postgres, another infra project, or another shared-infra identity
- if the existing shared infra is unhealthy, unreachable, misnamed, or incompatible, fail fast and report the blocker explicitly
- only create shared infra when shared mode is explicitly selected, the canonical shared infra is absent, and the service owns a safe idempotent bootstrap path

#### Kubernetes/OpenShift

Rules:
- PostgreSQL, Redis, RabbitMQ, and the OTel Collector are external inputs of a release; the organization creates the database, role, and RabbitMQ vhost (deploy EO-03, EO-05), and no release creates a Postgres
- the operator grants privileges with the deploy script `<repo>/scripts/db-ensure-privileges.sh` (idempotent), once per service after the database and role exist and before the first apply
- keep the app runtime tuple explicit: the database defaults come from the service contract and the credentials from the service's runtime Secret

#### Docker Compose and Docker Swarm shared mode

Rules:
- in Docker shared mode, reuse the canonical shared infra project and canonical shared Postgres instead of creating a second service-local Postgres when shared infra already exists
- wrapper scripts may bootstrap the canonical shared infra only when it is absent and shared mode is explicitly selected
- wrapper scripts must fail fast on unhealthy or incompatible existing shared infra instead of auto-falling back to a new local Postgres

### Mode 2 - External Postgres

This mode is operator-selected explicitly.

Rules:
- use the explicit app runtime tuple `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME`, and `DB_PASSWORD`
- do not auto-switch into shared mode just because shared infra is discoverable
- do not create shared infra in external mode
- in Kubernetes/OpenShift external mode, the service's runtime Secret and its contract's database defaults supply the full app tuple from an operator-managed external database
- in Docker Compose and Docker Swarm external mode, allow the app to connect directly to an external database without starting shared Postgres
- if the external database and user already exist, allow provisioning to be disabled

### Provisioning and admin separation

Rules:
- treat `DB_PROVISION_*` and equivalent bootstrap or admin credentials as a separate provisioning path, not as part of the app runtime tuple
- only use `DB_PROVISION_*` when the selected mode requires service-owned database or schema provisioning
- in external mode, `DB_PROVISION_*` may target the external server for one-time or idempotent provisioning, but that must not create or imply a second runtime Postgres
- in shared mode, `DB_PROVISION_*` may help provision the service-owned database, schema, user, or grants inside the canonical shared Postgres, but that must not create a second Postgres instance

## Long-lived Laravel runtime backstops

A leak in one long-lived PHP process must not take a service down silently. The runtime kit's generated
entrypoint carries three backstops for every role it renders; a service changes the values, never the mechanism.

| Backstop | Keys or flags | Default | Behaviour |
|---|---|---|---|
| PID watchdog | `PID_WATCHDOG_WARN_RATIO`, `PID_WATCHDOG_RESTART_RATIO`, `PID_WATCHDOG_INTERVAL_SECONDS` | `0.80`, `0.95`, `15` | Samples the container's PID controller. At the warn ratio it writes the event `runtime.pid_saturation` and asks for a graceful reload (Swoole workers) or shutdown (queue and scheduler roles). At the restart ratio the entrypoint exits with status 75, so the restart policy, the failed health check or the liveness probe recovers the container. |
| Octane request limit | `OCTANE_MAX_REQUESTS` | `1000` | Exported before Laravel caches its config. A value that is not a positive integer stops the start. |
| Queue worker lifetime | `queue:work --max-jobs=200 --max-time=1800` | fixed in the generated command | A worker exits after 200 jobs or 1800 seconds and is restarted. |

`20-operational-and-observability-contract.md` owns the event's fields. The watchdog needs a finite PID limit on
the workload; an unlimited controller gives it no ceiling. A Go service does not run this entrypoint.

## WA snapshot job

The job is the contract's `onDemandJobs.waSnapshot` in `content` and `comment`. Status:
`95-fleet-conformance.md`.

**Owner ruling, 2026-12-04** (replaces the 2026-12-03 manual-only ruling). Deploy runs the bootstrap
automatically only when WA lacks initial data. The job is safe against repetition and concurrency. The
manual operator job stays, for repair.

**Engineering choice under the ruling.** Each item is explicitly changeable without a new ruling:

- Deploy runs it at most once per Deploy.
- It is single-flight, through `Cache::lock` on Redis.
- It exits `0` only when delivery is confirmed. It never decides whether WA has data.
- Inside the lock, before it writes the start marker: when an earlier run of the service still has pending
  rows, it writes nothing, drains that run, and exits with that run's status
  (code `WA_SNAPSHOT_PREVIOUS_RUN_PENDING`).
- Its exit codes are in the table below.

| Exit | Meaning |
|---|---|
| `0` | delivery confirmed |
| `1` | failed or crashed |
| `2` | not yet confirmed, a missing binding included |
| `3` | invalid input |
| `4` | another run holds the lock |
| `5` | the lock store is unavailable or the lock was lost |

## Shared Docker network contract

The canonical Ala shared Docker network is:
- `alaa-shared-network`

Rules:
- attach every Ala service that needs cross-repo Docker communication to `alaa-shared-network`
- create the shared network automatically when it does not exist
- do not require operators to create the network manually before first deploy
- keep cross-service Docker DNS on the shared network instead of inventing per-repo isolated networks when inter-service routing is required

## Shared Docker infra contract

The canonical Ala shared Docker infra identity is:
- `alaa-shared-infra`

Rules:
- if the canonical shared infra exists, must reuse it
- if the canonical shared infra exists, must not create a second shared-infra copy, another Postgres, or a renamed sibling infra project
- if the canonical shared infra exists but is unhealthy, unreachable, misnamed, or incompatible, fail fast and report the blocker explicitly
- only create the canonical shared infra when it is absent, shared mode is explicitly selected, and the service bootstrap owns a safe, idempotent creation path
- keep shared infra names stable across repos so services can discover the same Postgres, Redis, RabbitMQ, ClickHouse, or equivalent dependencies
- do not create a second copy of shared infra in shared mode

### Shared infra endpoints and reachability (verified 2026-07-19 — read this before claiming an infra service is missing)

Exact identity — there is no "alaa-infra-share" or "alaa-infra-network"; the only canonical names are:
- Compose project: `alaa-shared-infra` (env knob `DOCKER_SHARED_INFRA_PROJECT`)
- Docker network: `alaa-shared-network` (env knob `DOCKER_SHARED_NETWORK_NAME`)

In-network DNS aliases (containers attached to `alaa-shared-network` connect with these; never container names):

| Dependency | In-network endpoint | Host-published port (1-prefix rule) |
| --- | --- | --- |
| PostgreSQL | `postgres:5432` | `127.0.0.1:15432` |
| Redis | `redis:6379` | `127.0.0.1:16379` |
| RabbitMQ | `rabbitmq:5672` (mgmt `rabbitmq:15672` in-network) | `127.0.0.1:15672` (AMQP); deploy's file also publishes the management API on `127.0.0.1:15673`, which a host-run topology job needs |
| ClickHouse | `clickhouse:9000` or `shared-clickhouse:9000` (HTTP `:8123`) | `127.0.0.1:19000` (HTTP `127.0.0.1:18123`) |
| Adminer | `adminer:8080` | `127.0.0.1:9093` |

Owner standardization (2026-07-19): every shared-infra protocol port is host-published on `127.0.0.1` with a
**"1"-prefixed default** (5432→15432, 6379→16379, 5672→15672, 9000→19000, 8123→18123) through the generators'
`*_FORWARD_PORT` knobs. This skill owns the canonical names, the endpoint table, and the reuse-or-fail-fast
obligation; `$service-runtime-kit-governance` owns which generator variable carries each value and which kit
version ships it. Read that skill for the variable and version, and never pin a kit version in this file.
Two hard rules: (1) **services running in Docker always connect to the in-network aliases**, never the
host-published ports — those exist for host tools, local SDKs, and host-run tests; (2) destructive or
exact-assertion tests still use a disposable container, never the shared instance's data.

Shared Redis authentication (one rule): the shared local Redis reads `REDIS_PASS`. Non-blank starts Redis with `requirepass` and the health check authenticates with the same value; blank keeps the private local default without authentication. `service-runtime-kit` and deploy's `docker-compose-dev-only-infra.yaml` use one startup form: `--appendonly yes`, the password expanded inside the container (`sh -c` with `$$REDIS_PASSWORD`, never in argv), and `docker-entrypoint.sh` kept so the drop to the `redis` user survives. `alaa-go-chi` matches auth and AOF but still execs `redis-server` without `docker-entrypoint.sh` (Redis runs as root) and uses other health-check timings, so a recreate from a go-chi file changes the container config. Whichever generator recreates the container last would otherwise change auth or persistence, so every consumer's generated shared-infra file must carry this form. A password set with `CONFIG SET` is lost on restart and is not a supported setting. Each service's local runtime needs the same value: Laravel sets both `REDIS_PASS` (read by the generated shared-infra file) and `REDIS_PASSWORD` (read by the app); Go sets `REDIS_PASS`; an app that reads a URL embeds the password in it (for example `redis://:<pw>@redis:6379/0`). Never derive `REDIS_PASS` from `REDIS_PASSWORD`: Laravel's `REDIS_PASSWORD=null` would become a literal password.

Shared ClickHouse authentication (one rule): the shared local ClickHouse reads `CLICKHOUSE_ADMIN_USER` and `CLICKHOUSE_ADMIN_PASSWORD` from the untracked service `.env`; neither is required, because a required value would break every consumer that has no ClickHouse env. Non-blank creates that admin account with access management and removes the `default` user. Blank keeps the private local default: a passwordless `default` user with access management, reachable only on the shared network and `127.0.0.1`. Account creation follows the split stated under the fleet infrastructure policy above: deploy uses the admin account, a service uses its own schema login. The health check calls the auth-free HTTP `/ping`, so it holds in either mode. A credential change applies only when the container is recreated. `service-runtime-kit`, deploy's `docker-compose-dev-only-infra.yaml` and the `alaa-go-chi` scaffold carry the same block; the scaffold differs only in its network key. Every generator's shared-infra file must carry the same block, because the generator that recreates the container last decides its auth and persistence.

Environment philosophy (owner-finalized 2026-07-19): committed `.env` values and examples are written for the
**Docker deploy** — in-network aliases (`amqp://…@rabbitmq:5672/`, `redis://redis:6379/0`,
`postgres://…@postgres:5432/<db>`, `clickhouse:9000`). When a service deploys to Kubernetes/OpenShift instead, the
operator sets that environment's own endpoints (external managed infra hosts, or in-namespace service DNS) —
the env KEYS are the stable contract, the VALUES are deployment-environment-owned.

## Canonical service naming and Docker DNS contract

Rules:
- keep the top-level Compose or stack project name aligned with the service slug such as `auth`, `gateway`, `comment`, `ticket`, `vod`, or `wa`
- for PHP or Laravel HTTP entry services, expose the canonical internal app alias `<service>-platform-app-php`
- use the HTTP-serving app service, not workers, as the canonical backend alias
- make gateways, reverse proxies, and internal Docker callers target the canonical alias instead of replica container names or node IPs
- in Swarm, configure the canonical HTTP service with `endpoint_mode: vip` or an equivalent stable service-DNS behavior
- when a service is not PHP-based, expose one stable internal DNS name and document the equivalent canonical alias explicitly
- in `deploy/service.yaml`, a class `go` service's primary workload sets `serviceNameIsRelease: true`, and its cluster Service and local route target keep the service name; every other workload is `<service>-<workload>`, for example `wa` and `wa-api`. The gateway assembles class `go` siblings as `{serviceName}:{containerPort}`. The PHP alias rule above is unchanged (owner, 2026-11-14)

## Gateway routing contract for Docker runtimes

Rules:
- in Docker Compose and Docker Swarm, gateway-side backend discovery uses direct DNS against the canonical backend alias
- do not couple gateway config to replica names, task IDs, or host IP lists

## Docker Compose VM scale unit

Owner decision 2026-10-10. Applies when Ala services run under Docker Compose without Swarm on operator-provided VMs; each VM is one scale unit.

- Run only Ala services on the VM. Postgres, RabbitMQ, Redis and other infrastructure run outside it, reached through the external-mode host, port and credential envs. Never run a per-VM copy of business or authorization truth: a revoke written on one VM would not reach the others.
- Keep every service stateless: no container volume holds business, authorization or queue state, so a VM can be added or removed without data loss.
- Publish no host port except the gateway entry; the operator's load balancer spreads requests across the VMs' gateways. Loopback ports for local tools stay in an opt-in overlay.
- Set each service's replica count, CPU and memory by env. A replicated service declares no `container_name` and no fixed host port; callers use its canonical alias.
- Grow one VM's profile while the operator's VM envelope allows it, then add a VM with the same profile.
- Per service, raise one instance's CPU and memory first while each added core still delivers at least 80% of the previous core's throughput on the target VM. Add replicas first when the process is single-threaded (PgBouncer uses one core per instance), when an instance reaches a hard per-instance limit, or when availability needs two instances.
- Derive each pool-holding instance's connections from the shared budget (budget divided by instances); adding instances never multiplies database connections. `22-failure-load-and-deprecation-contract.md` owns the budget.
- Every worker and queue consumer runs on every VM, so it must stay correct with N concurrent instances (competing consumers, row claims, idempotent effects). Run a worker not yet proven N-safe on one designated VM only.
- keep gateway backend naming aligned with the service-owned canonical alias
- when a backend is not yet wired into the shared Docker runtime, document the gap instead of inventing alternate names

## Infra bootstrap and service-owned data contract

Rules:
- before app startup, ensure the required shared infra exists or can be reused safely
- keep infra bootstrap idempotent so repeated deploys converge instead of drift
- each service owns its own database, schema, user, grants, and bootstrap data inside the shared infra
- for PostgreSQL-backed services, provision a dedicated database and/or schema and service user, then apply the required grants idempotently
- in shared mode, do that provisioning inside the canonical shared Postgres instead of creating a new Postgres instance
- in external mode, provision against the explicit external server only when external provisioning is intentionally enabled
- do not treat app runtime credentials as bootstrap or admin credentials
- preserve the administrator or `postgres` maintenance path instead of narrowing infra access so far that emergency operations break
- for ClickHouse-backed services, create the service-local database, users, and DDL idempotently before assuming runtime readiness
- do not couple one service to another service's application schema or service-owned tables

## Secret and key material contract

Rules:
- never bake application secrets, App keys, Passport keys, or runtime credentials into images or committed files
- in Kubernetes/OpenShift, reference pre-existing per-service Secrets by name; the operator creates them with the deploy script `<repo>/scripts/sync-openshift-secret.sh` (flow B in `16-infrastructure-services-and-delivery-artifacts.md`), and a release fails clearly when a required Secret or key is absent
- in Docker Compose and Docker Swarm, let wrapper scripts generate, synchronize, or provision the runtime secret material before bringing services up
- auth owns its own App key and Passport private and public key pair
- gateway may consume only the auth public key required to verify access tokens
- in Docker runtimes, synchronize the gateway copy of the auth public key automatically instead of relying on manual operator copying
- in Swarm, prefer external secrets with explicit `uid`, `gid`, and restrictive file `mode`

## Registry contract

Rules:
- pull and push every image and OCI artifact, first-party or public upstream, only through internal Nexus; there is no public-registry fallback, and an image missing from Nexus is an import task (Nexus entry in `16-infrastructure-services-and-delivery-artifacts.md`)
- treat the Nexus-only rule as mandatory for every image in Ala repositories, including CI helper images, validation images, OpenFGA runtime or CLI images, and Dockerfile base images
- take the registry address from `DOCKER_REGISTRY`; in Ala GitLab pipelines use `MAIN_DOCKER_REGISTRY` with `MAIN_DOCKER_REGISTRY_USER` and `MAIN_DOCKER_REGISTRY_PASS`
- the image pull Secret is a deploy input: `MAIN_IMAGE_PULL_SECRET_NAME` is optional with an empty default (whether Nexus needs one is deploy EO-07); a service repository sets no pull Secret
- keep registry credentials explicit in CI and runtime configuration; whether cluster pulls need a Secret is deploy EO-07
- keep the repo-local environment variable names explicit in docs and CI, even when different repos choose slightly different variable names
- do not leave Kubernetes pull-secret values cosmetic; if a deploy script sets `image.pullSecrets` or an equivalent field, the chart or manifest must render that field into the pod spec

## Testing and validation contract

Rules:
- treat PostgreSQL and any service-required infra such as Redis, RabbitMQ, or ClickHouse as the production truth
- for Laravel services, also support fast tests and runtime validation on SQLite unless a documented blocker makes that impossible
- keep SQLite support as a test and validation acceleration path, not as a substitute for production readiness checks
- validate Docker configuration before deploy and fail fast on missing secrets, invalid Compose models, or missing bootstrap prerequisites
- keep service-level readiness checks aligned with the dependencies the service actually owns

## Review checklist

Flag a problem when you see:
- no `deploy/service.yaml` for the Kubernetes/OpenShift production path
- no Compose or no Swarm story and no explicit blocker
- no shared `service-ci-kit` baseline for an Ala service image, outside the [Milestone 1 exception](#gitlab-cicd-baseline-contract)
- a releasable chart, release values, deploy job, or cluster credential in a service repository
- a non-thin `.gitlab-ci.yml` in a service repo that should use the shared kit
- shared `ci/scripts/*` or local semantic-release helper trees reintroduced into a service repo
- undocumented divergence from the shared kit baseline
- no explicit shared-versus-external Postgres mode selection
- no `alaa-shared-network` use where cross-service Docker routing is required
- no reuse or bootstrap path for `alaa-shared-infra`
- a service-local Postgres or sibling infra project being created while canonical shared infra already exists
- automatic fallback from shared mode to a new local Postgres
- implicit switching between shared and external Postgres modes
- `DB_PROVISION_*` or equivalent bootstrap credentials being treated as the app runtime tuple
- gateway or another proxy targeting replica names, task IDs, or host IPs instead of the canonical backend alias
- no canonical `<service>-platform-app-php` alias for a PHP or Laravel HTTP service and no documented equivalent
- secrets or keys copied manually instead of being generated, synchronized, or mounted by the deploy path
- direct public-registry pulls instead of internal Nexus
- no private-registry story for first-party images or OCI artifacts
- no SQLite fast-test path for a new Laravel service and no documented blocker
