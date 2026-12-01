# Runtime Contract Map

Use this reference when you need to know which file or variable to change and what effect that change has.

This map reflects the latest `service-runtime-kit` behavior described by the shared renderer and README, including the bootstrap support files, RabbitMQ compatibility aliases, Redis runtime endpoints, null-port handling, and service-owned logging policy.

## Core Principle

The service repo owns the runtime input contract.

Generated files such as `docker-compose*.yml`, `scripts/docker/*`, `docker/octane/*`, `docker/pgbouncer/*`, `docker/vector/*`, and `docker/shared-infra.dev.yml` are outputs.

Useful shorthand:

- variables ending in `*_DEFAULT` usually change a generated fallback value
- variables ending in `*_ENV` usually change which env variable name generated files read from

### Generated Outputs

The generated set under the globs above is `docker-compose.yml`, `docker-compose.dev.yml`, `docker-compose.swarm.yml`, `scripts/docker/up-local.sh`, `scripts/docker/provision-postgres.sh`, `scripts/docker/provision-rabbitmq.sh`, `scripts/docker/ensure-local-secrets.sh`, `scripts/docker/ensure-swarm-runtime-secrets.sh`, `scripts/docker/write-pgbouncer-userlist.sh`, `scripts/docker/composer-with-nexus.sh`, `scripts/docker/composer-nexus-guard.php`, `scripts/docker/apk-with-nexus.sh`, `scripts/docker/ensure-shared-infra.py`, `scripts/docker/build-infra-ca-bundle.py` (present only while `RUNTIME_INFRA_CA_BUNDLE` is set), `docker/shared-infra.dev.yml`, `docker/vector/vector.yaml`, `docker/octane/*` (entrypoint, start, healthcheck and `report-pid-pressure.php`), and `docker/pgbouncer/*`, and, on a kit release after `v10.0.1`, `scripts/docker/runtime-render.stamp`. On such a release, each generated file that can hold comments carries, right after its `GENERATED FILE` header, an agent note that names its owning inputs, the regenerate commands and the consumer-rollout rule; `agent_doc_block` in the kit's `scripts/render-runtime.sh` is its single definition. The kit's own `AGENTS.md` states the kit-side rules. `SKILL.md` "Non-negotiable Rule" holds the constraint and the one allowed exception.

Generation time and run time differ:

- `scripts/runtime/render-runtime.sh` is the generation-time entrypoint and needs `service-runtime-kit` resolvable.
- Generated outputs are standalone at run time and must not call back into `../service-runtime-kit`; one that does is a shared-kit defect.
- `bash scripts/docker/up-local.sh` defaults to `prod` when given no mode argument; `dev` and `swarm` are the other modes. `swarm` runs the same pre-start jobs, then `docker stack deploy`. A raw `docker stack deploy` of the Swarm file skips those jobs and is unsupported.

## Tuning Values This Skill Does Not Choose

These knobs are configurable only here, but the values are doctrine owned elsewhere. Take the value from the owner; do not pick a number from local reasoning.

- `PGBOUNCER_POOL_MODE_DEFAULT`, `PGBOUNCER_DEFAULT_POOL_SIZE_DEFAULT`, `PGBOUNCER_MAX_CLIENT_CONN_DEFAULT`, the worker `tries` and `timeoutSeconds` in `deploy/service.yaml`, `DB_PROVISION_LOCK_TIMEOUT_SECONDS_DEFAULT` — `alaa-reliability-sla` for pool-sizing and retry doctrine; `alaa-services-contract` `references/22-failure-load-and-deprecation-contract.md` for Ala values.
- any generated telemetry variable — `alaa-observability-soc`.

## Service-Owned Files And What They Are For

| File | Role | Typical use |
|---|---|---|
| `deploy/service.yaml` | the service contract; the kit reads its `workloads` and `preDeployJobs` | worker and scheduler services, their queues, tries, timeout, sleep and stop grace, and the pre-start jobs (see "Contract-Derived Runtime") |
| `.env` | normal service application env | app name, app mode, logging channel, DB credentials, RabbitMQ credentials, Redis host, direct app port values |
| `runtime/service.runtime.env` | main runtime generation contract | service identity, image, naming, toggles, kit-consumed defaults, PgBouncer mode, worker mode and prefetch |
| `runtime/runtime-kit.env` | bootstrap and version pin | where the kit comes from, which ref to use, whether auto-fetch is enabled |
| `runtime/secret-files.env` | local and Swarm file-backed secret contract | secret filenames, source env names, external Swarm secret names |
| `runtime/env.common.extra` | extra env for all generated runtime services | shared app, worker, and scheduler env lines |
| `runtime/env.app.extra` | app-only extra env | web or Octane-only settings |
| `runtime/env.worker.extra` | worker-only extra env | queue worker specific settings |
| `runtime/env.scheduler.extra` | scheduler-only extra env | scheduler specific settings |
| `runtime/README.md` | generated service-facing guide | explains supported runtime entrypoints and extension points; improve in `service-runtime-kit`, not ad hoc in one service |
| `runtime/hooks/before-provision/*` | pre-DB bootstrap hook stage | custom checks or preparation before provisioning |
| `runtime/hooks/after-provision-admin/*` | post-admin connection hook stage | logic that needs admin DB connection to have finished |
| `runtime/hooks/after-provision-db/*` | post-app DB bootstrap hook stage | logic after schema ownership and grants are applied |
| `runtime/hooks/before-migrate/*` | app-stage hook | only an `exec` of one contract `preDeployJobs` command (see "Hooks") |
| `runtime/hooks/after-migrate/*` | app-stage hook | only an `exec` of one contract `preDeployJobs` command (see "Hooks") |

Hooks must be executable regular files.

## Support Files Seeded By The Shared Kit

Render copies these only when missing:

| File | Role |
|---|---|
| `scripts/validate_runtime.php` | shared runtime validation helper |
| `runtime/env.common.extra`, `runtime/env.app.extra`, `runtime/env.worker.extra`, `runtime/env.scheduler.extra` | starter extension files |

If the helper's behavior should change for all services, fix `service-runtime-kit`.

The kit no longer ships the BOM/LF repo-support pack (`.gitattributes` managed block, `.githooks/*`, `scripts/setup-git-hooks-bom.sh`). Render and bootstrap retire an existing installation through the kit's `scripts/cleanup-repo-support.py`, which deletes only files matching the digests in the kit's `contracts/retired-repo-support.json` and preserves modified files with a warning. Never restore those files in a service.

Render overwrites generated guidance such as `runtime/README.md`, so a service-local edit to it is lost on the next render; change it in `service-runtime-kit`.

## `.env`

Keep normal application env here.

Typical values that belong in `.env`:

- `APP_NAME`
- `APP_ENV`
- `APP_DEBUG`
- `LOG_CHANNEL`
- `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME`, `DB_PASSWORD`
- `RABBITMQ_HOST`, `RABBITMQ_PORT`, and RabbitMQ user and password values
- `REDIS_HOST`, `REDIS_PORT`, `REDIS_CACHE_HOST`
- direct app and infra publishing values: the variables named by `APP_PORT_ENV`, `DEV_APP_PORT_ENV` and `ADMINER_PORT_ENV` (see "Ports And Exposed Env Variable Names"), `POSTGRES_FORWARD_PORT`, `PGBOUNCER_FORWARD_PORT`, `CLICKHOUSE_FORWARD_PORT`, `CLICKHOUSE_HTTP_FORWARD_PORT`
- shared ClickHouse values `CLICKHOUSE_IMAGE` (full image override; the generated default is the Nexus reference built from `DOCKER_REGISTRY`), `CLICKHOUSE_ADMIN_USER` and `CLICKHOUSE_ADMIN_PASSWORD` (`alaa-services-contract` owns their semantics)

Important current behavior:

- to make Laravel logs visible in `docker logs`, set `LOG_CHANNEL=stderr` in the service `.env`
- do not solve logging visibility by forcing a shared `LOG_STACK` override in the kit
- for host-side local tooling, `.env` may still use values such as `REDIS_HOST=127.0.0.1`

## `runtime/runtime-kit.env`

| Variable | Change this when | Effect |
|---|---|---|
| `SERVICE_RUNTIME_KIT_PROJECT` | the kit lives in a specific GitLab project path | enables archive download when the kit is not already local |
| `SERVICE_RUNTIME_KIT_PROJECT_NAME` | the kit uses a different repo name in the same namespace | changes the derived archive source |
| `SERVICE_RUNTIME_KIT_REF` | you need a newer or older tagged kit version | changes which kit version is fetched or expected |
| `SERVICE_RUNTIME_KIT_ARCHIVE_URL` | you want a direct archive source instead of project derivation | bypasses derived GitLab archive URL building |
| `SERVICE_RUNTIME_KIT_GITLAB_API_V4_URL` | the GitLab API base URL is not standard | changes archive URL derivation |
| `SERVICE_RUNTIME_KIT_TOKEN` | local download needs an explicit private token | lets wrappers fetch a private archive |
| `SERVICE_RUNTIME_KIT_AUTO_FETCH` | wrappers should download the kit automatically when missing | turns archive fetch on or off |
| `SERVICE_RUNTIME_KIT_AUTO_REFRESH` | wrappers should replace an older local kit automatically when refs differ | allows refresh by ref mismatch |
| `SERVICE_RUNTIME_KIT_PREFER_SHARED_PARENT` | one shared sibling kit should win over a local cache | prefers `../service-runtime-kit` over a repo-local copy when valid |

## `runtime/service.runtime.env`

Use this file for runtime-kit-specific metadata and generation defaults, not for normal service secrets or baseline app env.

### Service Identity And Image

| Variables | Use for | Generated effect |
|---|---|---|
| `SERVICE_NAME` | stable logical name of the service | used in generated naming and messaging |
| `SERVICE_IMAGE_VAR` | env variable name that holds the service image | changes which env var generated files reference for image selection |
| `SERVICE_IMAGE_DEFAULT` | fallback image tag | changes the default image used when the env override is absent |

### Project, Stack, Volume, And Shared Infra Naming

| Variables | Use for | Generated effect |
|---|---|---|
| `DOCKER_PROJECT_NAME_DEFAULT` | default Compose project name | changes generated `name:` and related naming fallbacks |
| `DOCKER_DEV_PROJECT_NAME_DEFAULT` | default dev project name | changes dev-mode Compose naming fallback |
| `DOCKER_STACK_NAME_DEFAULT` | default Swarm stack name | changes generated Swarm naming fallback |
| `DOCKER_VOLUME_PREFIX_DEFAULT` | default named-volume prefix | changes generated named-volume fallbacks |
| `DOCKER_SHARED_NETWORK_NAME_DEFAULT` | shared network fallback | changes the network name generated files refer to |
| `DOCKER_SHARED_INFRA_PROJECT_DEFAULT` | shared infra project fallback | changes generated cross-project naming references |

### Ports And Exposed Env Variable Names

These defaults are still consumed by the current kit. Service `.env` values can override them.

| Variables | Use for | Generated effect |
|---|---|---|
| `APP_PORT_ENV` | external env variable name for the main app port | changes the variable name referenced by generated files |
| `APP_PORT_DEFAULT` | fallback external app port | changes the default host port for the main app service |
| `DEV_APP_PORT_ENV` | external env variable name for dev app port | changes the variable name used by dev runtime files |
| `DEV_APP_PORT_DEFAULT` | fallback dev app port | changes the default dev host port |
| `ADMINER_PORT_ENV` | external env variable name for Adminer port | changes the variable name referenced by generated files |
| `ADMINER_PORT_DEFAULT` | fallback Adminer host port | changes the default Adminer port |

Current detail:

- the `*_PORT_ENV` values name the `.env` variable that overrides each default; the kit's starter contract sets `APP_PORT_EXTERNAL` (production Compose), `APP_PORT` (dev Compose) and `ADMINER_PORT_EXTERNAL`. Read the service's own `runtime/service.runtime.env` for its names
- setting that named variable, `POSTGRES_FORWARD_PORT`, or `PGBOUNCER_FORWARD_PORT` to `null` in `.env` disables that host publishing after rerender
- `CLICKHOUSE_FORWARD_PORT=null` or `CLICKHOUSE_HTTP_FORWARD_PORT=null` disables that host port in the rendered `docker-compose.yml` after rerender; the static `docker/shared-infra.dev.yml` does not honor `null` and always publishes both

### Build And Container Defaults

| Variables | Use for | Generated effect |
|---|---|---|
| `DOCKER_REGISTRY_DEFAULT` | required registry prefix for Composer, infrastructure, Vector and Octane base image defaults | changes the `${DOCKER_REGISTRY:-…}` fallback in generated files; render fails when absent |
| `OCTANE_BASE_IMAGE_DEFAULT` | default Octane runtime base image | changes Docker build arg fallback |
| `COMPOSER_IMAGE_DEFAULT` | required complete Composer image reference with an exact tag, optional digest | supplies `COMPOSER_IMAGE` to the Dockerfile build and the generated `composer` service; render fails when absent |
| `WWWUSER_DEFAULT`, `WWWGROUP_DEFAULT` | container user and group defaults | changes build args and runtime env fallbacks |
| `TZ_DEFAULT` | timezone fallback | changes generated container env default |

Current detail:

- `PUBLIC_DOCKER_REGISTRY`, `PRIVATE_DOCKER_REGISTRY` and the split Composer version inputs are retired and are not compatibility aliases
- `PGBOUNCER_IMAGE` and `VECTOR_IMAGE` are operator inputs with no default and no `*_DEFAULT` key: generated Compose and Swarm fail closed without them. Set both in the service `.env` as a `@sha256:` digest reference in the `DOCKER_REGISTRY` registry and document them in `.env.example`

### Runtime Topology Toggles

| Variables | Use for | Generated effect |
|---|---|---|
| `RUNTIME_WORKER_ENABLED` | declare whether the contract has worker workloads | must equal worker presence in `deploy/service.yaml`; render and validate fail on a mismatch |
| `RUNTIME_SCHEDULER_ENABLED` | declare whether the contract has a scheduler workload | must equal scheduler presence in `deploy/service.yaml`; render and validate fail on a mismatch |
| `RUNTIME_APP_ENABLED` | version-specific app toggle metadata | verify current consumption before relying on it |
| `SCHEDULER_MODE` | service-owned scheduler metadata | use only if adjacent tooling reads it explicitly |
| `K8S_SCHEDULER_MODE` | deployment-adjacent scheduler metadata | do not assume local runtime consumes it |

### Database Provisioning

| Variables | Use for | Generated effect |
|---|---|---|
| `DB_CONNECTION_DEFAULT` | default DB driver | changes generated `DB_CONNECTION` fallback |
| `DB_DATABASE_DEFAULT`, `DB_USERNAME_DEFAULT`, `DB_PASSWORD_DEFAULT` | service DB defaults | change generated DB env fallbacks and provisioning defaults |
| `DB_PROVISION_ENABLED_DEFAULT` | enable or disable generated DB bootstrap behavior | changes generated provisioning behavior |
| `DB_PROVISION_HOST_DEFAULT`, `DB_PROVISION_PORT_DEFAULT` | where provisioning connects | change generated provisioning defaults and PgBouncer database entries |
| `DB_PROVISION_ADMIN_DATABASE_DEFAULT`, `DB_PROVISION_ADMIN_USERNAME_DEFAULT`, `DB_PROVISION_ADMIN_PASSWORD_DEFAULT` | admin connection defaults for bootstrap | change generated provisioning defaults |
| `DB_PROVISION_LOCK_TIMEOUT_SECONDS_DEFAULT` | advisory-lock timeout fallback | changes generated provisioning script behavior |

Debug note:

- if changing `DB_HOST` alone does not fix provisioning, inspect whether generated provisioning uses `DB_PROVISION_HOST` or its defaults instead

### PgBouncer

| Variables | Use for | Generated effect |
|---|---|---|
| `PGBOUNCER_MODE` | choose dedicated, shared, or off | changes whether the generated runtime points the app at dedicated PgBouncer, shared PgBouncer, or direct Postgres |
| `SHARED_PGBOUNCER_HOST_DEFAULT`, `SHARED_PGBOUNCER_PORT_DEFAULT` | shared PgBouncer target defaults | change app DB host and port fallbacks in shared mode |
| `PGBOUNCER_LISTEN_PORT_DEFAULT` | dedicated PgBouncer listen port | changes generated dedicated PgBouncer service config |
| `PGBOUNCER_POOL_MODE_DEFAULT`, `PGBOUNCER_DEFAULT_POOL_SIZE_DEFAULT`, `PGBOUNCER_MAX_CLIENT_CONN_DEFAULT` | pool behavior defaults | change generated `docker/pgbouncer/pgbouncer.ini` |
| `PGBOUNCER_AUTH_TYPE_DEFAULT`, `PGBOUNCER_ADMIN_USERS_DEFAULT`, `PGBOUNCER_STATS_USERS_DEFAULT` | auth and operator defaults | change generated PgBouncer config |

Selecting `PGBOUNCER_MODE` is a runtime-topology decision this skill owns: `dedicated` when the service must not share a pooler's client-connection budget with peers, `shared` when it targets the canonical shared PgBouncer, `off` when the app connects straight to Postgres. `PGBOUNCER_POOL_MODE_DEFAULT` is a different decision — see "Tuning Values This Skill Does Not Choose".

### Queue And RabbitMQ

| Variables | Use for | Generated effect |
|---|---|---|
| `QUEUE_CONNECTION_DEFAULT` | default queue backend | changes generated queue env fallback |
| `RABBITMQ_USERNAME_DEFAULT`, `RABBITMQ_PASSWORD_DEFAULT`, `RABBITMQ_VHOST_DEFAULT` | broker credentials and vhost fallbacks | change generated queue env fallbacks |
| `RABBITMQ_QUEUE_DEFAULT` | default queue name | changes default queue names used by generated runtime |
| `QUEUE_WORKER_MODE`, `QUEUE_WORKER_PREFETCH_DEFAULT` | `queue:work` or `rabbitmq:consume`, and the consume prefetch | change the generated worker command form |

Current detail:

- generated env exports both `RABBITMQ_USER` / `RABBITMQ_PASS` and `RABBITMQ_USERNAME` / `RABBITMQ_PASSWORD`
- local bootstrap provisions the declared RabbitMQ queues and runs the contract `preDeployJobs` (for example `broker:topology ensure`) before workers start polling when `QUEUE_CONNECTION=rabbitmq`
- worker queues, tries and timeout are not set here: render refuses the keys listed under "Contract-Derived Runtime"

### Redis

| Variables | Use for | Generated effect |
|---|---|---|
| `REDIS_HOST_DEFAULT`, `REDIS_PORT_DEFAULT`, `REDIS_CACHE_HOST_DEFAULT` | service-level fallback values | change generated host-side Redis fallbacks |
| `REDIS_RUNTIME_HOST_DEFAULT`, `REDIS_RUNTIME_CACHE_HOST_DEFAULT`, `REDIS_RUNTIME_PORT_DEFAULT` | container-side Redis runtime endpoints | change generated container-to-container Redis connection defaults |

Current detail:

- generated containers use `REDIS_RUNTIME_*` values for Docker-network access
- this lets service `.env` keep host-side values such as `REDIS_HOST=127.0.0.1`

### Compatibility Flags And Legacy Aliases

| Variables | Use for | Generated effect |
|---|---|---|
| `LEGACY_DB_BOOTSTRAP_SCRIPT_ALIASES` | keep older script names available | causes the renderer to emit compatibility alias scripts |
| `COMPAT_COMPOSE_ALIASES` | keep older compose file names available | causes the renderer to emit compatibility alias files |

### Vector

`VECTOR_RUNTIME_ENABLED=true` renders one `<service>-vector` service per service repository from the generated `docker/vector/vector.yaml`; `false` renders the log and trace exporters off and never restores a direct Collector path. `VECTOR_REPLICAS` scales it in Swarm. `alaa-observability-soc` owns the pipeline's signal policy.

### Long-Lived Process Backstops

The generated entrypoint carries a PID watchdog (`PID_WATCHDOG_WARN_RATIO`, `PID_WATCHDOG_RESTART_RATIO`, `PID_WATCHDOG_INTERVAL_SECONDS`, critical exit status `75`), `start-octane.sh` refuses an `OCTANE_MAX_REQUESTS` that is not a positive integer, and the rendered `queue:work` command recycles the worker by job count and lifetime. Set the watchdog keys and `OCTANE_MAX_REQUESTS` in the service `.env`, then recreate the affected roles; the queue limits are fixed in the kit. `alaa-services-contract` `references/15-deployment-and-runtime-contract.md` "Long-lived Laravel runtime backstops" owns the defaults and behavior.

### Local Trust Bundle

`RUNTIME_INFRA_CA_BUNDLE`, set only in the untracked service `.env`, is a host path to a PEM file of extra certificates that local Compose PHP containers trust. When it is unset or its file is absent, the generated `up-local` fetches the leaf certificate of the Sentry DSN host and pins it (trust on first use). This is a local-development-only exception: Swarm and cluster paths never carry the bundle, and the key never goes in `runtime/service.runtime.env`. The kit's `contracts/runtime.README.md` owns the mechanics.

## `runtime/secret-files.env`

| Variables | Use for | Generated effect |
|---|---|---|
| `RUNTIME_SECRET_FILES_ENABLED` | enable file-backed secret flow | generated secret helpers and compose mounts use file-backed secret behavior |
| `SECRET_BUNDLE_KIND` | identify the expected secret bundle pattern | informs the secret contract used by helpers and humans |
| `SECRET_LOCAL_DIR` | local secret directory | generated secret helpers read and write under this directory |
| `APP_KEY_FILENAME`, `PASSPORT_PRIVATE_FILENAME`, `PASSPORT_PUBLIC_FILENAME` | local filenames | change which files the helpers expect and mount |
| `APP_KEY_SOURCE_ENV`, `PASSPORT_PRIVATE_SOURCE_ENV`, `PASSPORT_PUBLIC_SOURCE_ENV` | env variable names that point to source files | change which source env vars the helpers read |
| `APP_KEY_SWARM_SECRET_ENV`, `PASSPORT_PRIVATE_SWARM_SECRET_ENV`, `PASSPORT_PUBLIC_SWARM_SECRET_ENV` | env variable names used for external Swarm secret names | change which env vars generated Swarm files reference |
| `APP_KEY_SWARM_SECRET_DEFAULT`, `PASSPORT_PRIVATE_SWARM_SECRET_DEFAULT`, `PASSPORT_PUBLIC_SWARM_SECRET_DEFAULT` | fallback external Swarm secret names | change generated default Swarm secret names |

## `runtime/env.*.extra`

These files are the right place for extra environment lines that do not justify changing the shared kit.

| File | Applied to |
|---|---|
| `runtime/env.common.extra` | app, worker, and scheduler |
| `runtime/env.app.extra` | app only |
| `runtime/env.worker.extra` | worker only |
| `runtime/env.scheduler.extra` | scheduler only |

These files are optional to use, but the latest bootstrap flow seeds them so developers can discover the extension points immediately.

## Hooks

The kit runs these stages: `before-provision`, `after-provision-admin` and `after-provision-db` (DB stages), then `before-migrate` and `after-migrate` (app stages).

- A DB-stage hook may hold service-specific provisioning logic.
- An app-stage hook must be `#!/bin/sh` followed by exactly one line `exec <argv>`, where `<argv>` equals one contract `preDeployJobs` command; comments, blank lines and `set -e`, `-u` or `-o pipefail` are also allowed. Render, validate and the kit wrapper refuse any other app-stage hook, naming it. Move other logic into the application, for example into the `broker:topology ensure` job.
- A missing required stage directory or a non-executable hook fails the bring-up.

Do not fork generated helper scripts just to add a per-service command.

## Contract-Derived Runtime

This section and "Render Stamp" apply only in kit releases after `v10.0.1`; check the consumer's `SERVICE_RUNTIME_KIT_REF`. An older pin, or `RUNTIME_SERVICE_CONTRACT=none`, keeps worker keys in `runtime/service.runtime.env` and writes no stamp.

The kit reads `deploy/service.yaml` through its contract reader:

- each `role: worker` workload becomes one worker service named after the workload, with queues, sleep, tries and timeout from `queueWorker` and stop grace from `drain.terminationGracePeriodSeconds`; the worker heartbeat budget and margin are derived the way `deploy` derives them;
- a `role: scheduler` workload, which must be named `scheduler`, adds the scheduler service;
- every `preDeployJobs` entry runs with its exact argv, `migrate` first and the others by kebab-case name, after provisioning and before any worker, scheduler or stack deploy; a failed job exits non-zero and starts nothing.

Render fails when the contract is missing, unless `runtime/service.runtime.env` sets the explicit opt-out `RUNTIME_SERVICE_CONTRACT=none`, which keeps the legacy runtime-env worker keys and is refused while a contract exists. Render also fails when `runtime/service.runtime.env` sets a derived key: `QUEUE_WORKER_QUEUES_DEFAULT`, `QUEUE_WORKER_TRIES_DEFAULT`, `QUEUE_WORKER_TIMEOUT_DEFAULT`, `WORKER_SHUTDOWN_MARGIN_SECONDS_DEFAULT`, `WORKER_STOP_GRACE_SECONDS_DEFAULT`, `SCHEDULER_STOP_GRACE_SECONDS_DEFAULT`, `QUEUE_WORKER_TOPOLOGY`, `WORKER_HEARTBEAT_ACTIVE_BUDGET_SECONDS_DEFAULT` or `WORKER_HEARTBEAT_TIMEOUT_MARGIN_SECONDS_DEFAULT`. Render and validate need python3 in every mode, and PyYAML when a contract is present.

## Render Stamp

Render writes `scripts/docker/runtime-render.stamp` as its last step. It records the kit version, a hash of the contract projection the render consumed, hashes of `scripts/docker/up-local.sh` and the three Compose files, and hashes of the render inputs `runtime/service.runtime.env`, `runtime/secret-files.env` and `runtime/env.*.extra`. `validate-runtime.sh` and the kit wrapper recompute it and fail, naming the path, before any Docker call. A stamp mismatch means an input changed without a rerender or an output was edited: rerender, never edit the stamp. `.env`, `runtime/hooks/**` and the other generated helpers are not stamped.

## Kit Version And Staleness

A stale kit emits correct-looking output for the wrong contract, so treat staleness as a first suspect.

- A repo-local `.service-runtime-kit` cache is not harmless: after a fix lands in the shared kit, a stale cache keeps reproducing the old behavior. Confirm which source the wrapper resolved before concluding the shared fix failed.
- Do not assume a variable present in `runtime/service.runtime.env` is consumed by the kit this service is pinned to. To check one, resolve the kit source in use and search that kit's renderer and templates for the variable name. A variable no template reads is dead configuration, and setting it changes nothing.

## Kit Release Gates

The kit's `scripts/manual-release-kit.sh` needs `PGBOUNCER_IMAGE` and `VECTOR_IMAGE` for its gates. An exported value wins; otherwise it reads only those two assignments from the kit repository's own git-ignored `.env`, and exits before any gate when either is missing. `SKILL.md` "Working Method" holds the release authorization rule.

## Required `.env` Validation During Render

The current render flow fails early when required service `.env` values are missing.

At a minimum, expect validation of:

- `APP_NAME`
- `APP_ENV`
- `APP_DEBUG`
- `DB_CONNECTION`
- DB host, port, database, and username when the selected DB connection needs them
- `QUEUE_CONNECTION`
- RabbitMQ host, port, and one complete auth pair when `QUEUE_CONNECTION=rabbitmq`

If render fails on missing values, fix the service `.env` first. Do not patch generated outputs to bypass that validation.
