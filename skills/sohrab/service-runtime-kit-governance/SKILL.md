---
name: service-runtime-kit-governance
description: "Ownership, change and rollout governance for two shared kits: `service-runtime-kit` (generated local Docker Compose and Swarm runtime for Laravel or PHP services) and `service-ci-kit` (shared GitLab CI and the manual release publisher for Ala service images). Use when changing `runtime/*.env`, `runtime/hooks/**`, `scripts/runtime/**`, `deploy/service.yaml` as runtime input, generated `docker-compose*.yml`, `scripts/docker/**`, `docker/octane/**` or `docker/pgbouncer/**`, copied helpers such as `validate_runtime.php`, bootstrap or auto-fetch, a kit pin or include ref, `.gitlab-ci.yml` wiring, `scripts/manual-release.*`, or either kit, and when rolling a kit release out or deciding which layer owns a fix. Not for application logic. Route Kubernetes, OpenShift and Helm to /caas-arvan-kuber, generic GitLab syntax and Runner debugging to /alaa-gitlab-ci-cd, fleet CI and shared-infra contract values to /alaa-services-contract."
---

# Service Runtime Kit Governance

Load before changing any runtime-related file in a service repo driven by `service-runtime-kit`, any CI wiring driven by `service-ci-kit`, or either kit.

- `references/change-routing.md` — you must decide where a change belongs, or you need the regenerate command pair.
- `references/runtime-contract-map.md` — you must find which file or variable produces a behavior, which paths are generated, which knob owns a tuning value, or how to check the pinned kit.
- `references/debug-playbook.md` — a runtime path fails and the cause is not located.
- `references/cross-runtime-shared-infra.md` — shared Postgres, Redis, RabbitMQ, ClickHouse, or Adminer is touched, or a Go service on the `alaa-go-chi` kit is in scope.
- `references/ci-kit-governance.md` — you change a service's GitLab CI wiring, `service-ci-kit`, `scripts/manual-release.*`, or roll a CI kit release out to consumers.
- `references/source-map.md` — before relying on latest, current, or security-sensitive behavior.

## Goal

Every generated file in the repository is byte-identical to what a fresh render would produce from the current inputs. Every runtime change lands in the layer that owns it.

`service-runtime-kit` owns shared runtime generation. The service repo owns its supported runtime inputs, its `deploy/service.yaml` contract, and the copied thin wrappers under `scripts/runtime/`, and nothing more. `service-ci-kit` owns shared CI; `references/ci-kit-governance.md` holds its ownership split.

A kit change is finished only after every consumer has taken it: bumped the pin or include `ref:`, regenerated, validated and committed. Report each consumer not yet updated as pending, by name.

Keep repositories decoupled. Add no new read of a sibling checkout, no copy kept in sync with another repository, and no cross-repository snapshot or parity test. A value copied from another repository carries a one-line source comment and is updated by hand. The existing sibling sources that `references/change-routing.md`, `references/ci-kit-governance.md` "Coupling" and each kit's `AGENTS.md` name remain supported.

## Ownership Model

Classify before editing. `references/change-routing.md` holds the routing table and examples.

1. **Service-specific runtime contract change.** Choose this when the behavior is already supported for one service by an existing input file or variable. Worker and scheduler shape, worker timing and the pre-start jobs come from `deploy/service.yaml`; every other runtime setting comes from `runtime/`. Contract derivation, app-stage hook delegation and the render stamp exist only in kit releases after `v10.0.1`; check the consumer's `SERVICE_RUNTIME_KIT_REF`. An older pin, or `RUNTIME_SERVICE_CONTRACT=none`, keeps worker keys in `runtime/service.runtime.env` and writes no stamp.
2. **Shared runtime generation change.** Choose this when the request changes how runtime files are generated, or bootstrap support is copied, for many services. The fix belongs in the sibling `service-runtime-kit` repo, never in the generated file.
3. **Shared CI change.** Choose this when the request changes how a service image is built, labelled, smoke-tested, released or handed to `deploy`. The fix belongs in `service-ci-kit`; follow `references/ci-kit-governance.md`.
4. **Deployment concern, not local runtime.** Choose this when the request is cluster deployment rather than local Compose or Swarm.

Always put normal application env in the service `.env`. Never put it in `runtime/service.runtime.env`. That file carries only generation-time metadata, and the application never reads it at runtime.

## Non-negotiable Rule

Every path catalogued as a generated output in `references/runtime-contract-map.md` is an output, not an authoring surface. Only `AGENTS.md` or `CLAUDE.md` at the service repo root may declare an exception. Absent a statement there, treat the path as generated.

You may edit a generated file to reproduce or isolate a fault. Then: revert that edit, fix the owning layer, rerender, and confirm the regenerated file carries the change. When the pinned kit writes `scripts/docker/runtime-render.stamp`, never edit it: validate and the kit wrapper fail on any stamped file or input changed without a rerender, and editing a file together with its stamp line defeats the only check that catches it.

## Shared Runtime Contract Ownership

`alaa-services-contract` `references/15-deployment-and-runtime-contract.md` owns the canonical shared-infra identity, the reuse-or-fail-fast obligation, and the host-published port defaults. That contract outranks any single generator, so do not restate its values here. This skill owns only which generator variable expresses each: `DOCKER_SHARED_INFRA_PROJECT_DEFAULT`, `DOCKER_SHARED_NETWORK_NAME_DEFAULT`, `DOCKER_VOLUME_PREFIX_DEFAULT`, and the `*_FORWARD_PORT` knobs.

This skill owns generator behavior. A wrapper reuses an already-running shared instance untouched, and does not recreate it. On an indeterminable state, the wrapper refuses to recreate, so it does not clobber a peer's data.

## Working Method

**Service-specific change.** Edit the service-owned input. Regenerate and validate with the command pair in `references/change-routing.md`. Review the generated diff. Keep only the intended change.

**Shared `service-runtime-kit` change.**

1. Change the sibling `service-runtime-kit` repo.
2. Release the kit only with the user's explicit authorization.
3. In every consumer: bump the pin in `runtime/runtime-kit.env`, refresh the copied `scripts/runtime/*` wrappers when the bootstrap layer changed, rerender and validate. A consumer that consumes a breaking change also migrates its inputs as the kit's `docs/04-update-and-regenerate.md` describes.
4. Confirm that no generated file about to be committed carries secret material: no `APP_KEY` value, no Passport key contents, no DB or broker password, no token. Generated outputs are committed, so a secret rendered into one is a secret published. `alaa-services-contract` `references/15-deployment-and-runtime-contract.md` "Secret and key material contract" holds the contract. `alaa-security-review` owns the doctrine.
5. Commit each consumer's regenerated outputs locally, one commit per consumer, under the repository's local-commit rule. Push, tag and merge into another branch need the user's explicit authorization.

**Change to the shared contract both generators implement.** That contract is `alaa-services-contract`'s. A change to it must land in both `service-runtime-kit` and the `alaa-go-chi` kit, or the Laravel and Go fleets stop reusing one shared instance. When the `alaa-go-chi` kit is not in the workspace: change nothing in the shared contract, report which generator you can reach and which you cannot, and stop.

## Load-Dependent Configuration

This skill owns which generated file and variable carries a tuning value, never the value. For pool sizing, worker retry, and lock-timeout values, take the doctrine from `alaa-reliability-sla` and the Ala values from `alaa-services-contract` `references/22-failure-load-and-deprecation-contract.md`. Take generated telemetry values from `alaa-observability-soc`, and the PID watchdog, Octane request-limit and queue-recycling defaults from `alaa-services-contract` `references/15-deployment-and-runtime-contract.md`. Choose no number here. `references/runtime-contract-map.md` maps each knob to its owner and holds the `PGBOUNCER_MODE` topology rule.

## Expected Response Behavior

Before editing, state the ownership decision in one explicit sentence, such as:

- `This is a service-specific runtime contract change; I will update .env or runtime/.`
- `This is a shared runtime generation change; the real fix belongs in service-runtime-kit.`
- `This is a shared CI change; the real fix belongs in service-ci-kit.`
- `This is a deployment concern; it belongs in the deployment layer, not runtime generation.`

## Validation Standard

The work is complete only when all of these hold:

- The correct layer was chosen.
- No generated file was hand-edited as the final fix.
- Generated outputs affected by the change were regenerated.
- For a runtime change: `bash scripts/runtime/validate-runtime.sh` exited `0` (on a kit that writes `scripts/docker/runtime-render.stamp`, this also proves the stamp matches), or the blocker was named explicitly.
- For a CI kit change: `bash tests/run.sh` reported `<n> passed, 0 failed`.
- For any kit change: the rollout rule under "Goal" holds.
- The diff matches the intended behavior and carries no secret material.

## Failure Modes To Watch For

- editing `docker-compose*.yml` directly instead of the contract or the shared kit
- editing `scripts/docker/*.sh` directly instead of the contract, `runtime/` inputs or the shared kit
- writing an app-stage hook (`before-migrate`, `after-migrate`) that does more than `exec` one contract `preDeployJobs` command
- setting worker or scheduler shape, timing or heartbeat keys in `runtime/service.runtime.env` instead of `deploy/service.yaml`, on a kit after `v10.0.1` (Ownership Model item 1)
- editing `scripts/docker/runtime-render.stamp` to make validate pass
- putting normal app env into `runtime/service.runtime.env` when it belongs in `.env`
- mixing `service-runtime-kit` and `service-ci-kit` responsibilities

## When NOT to use

- The change is application logic — a controller, a job, a migration, a test — with no effect on generated runtime files, `runtime/*.env` values, hooks, or the kit pin.
- The repository consumes neither kit and no task proposes adopting one.
- The target is a Kubernetes, OpenShift, or Helm deployment. The description names its owner.

## What This Skill Does Not Own

The description names the deployment-side boundaries. Within local runtime, hand off these topics:

- image and container hardening: `alaa-docker-production`
- Laravel queue-worker and RabbitMQ application behavior: `alaa-laravel-job-rabbitmq` or `alaa-laravel-rabbitmq-ext-amqp`, by the installed driver package
- Postgres, PgBouncer and Redis data-layer design: `alaa-data-layer`
- model or effort selection: `alaa-prompting-guide`
- generic GitLab syntax, Runner mechanics and pipeline debugging: `alaa-gitlab-ci-cd`
- fleet CI obligations and their values: `alaa-services-contract`

## Subagent Strategy

Parallelize only after you decide the ownership class, and only when the task spans both the service repo and the sibling kit or touches more than three generated files. Use one read-only lane to inspect service-owned inputs and the generated diff. Use one read-only lane to inspect the sibling renderer, templates, or bootstrap files. Keep the ownership decision, the edit, the rerender, and the validation in the main lane, so the change cannot split across two layers.
