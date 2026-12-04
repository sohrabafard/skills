# Change Routing

Use this reference when the main question is where a runtime-related change should land.

## Fast Routing Table

| Request type | Correct layer | Edit here first | Do not start here |
|---|---|---|---|
| Change one service's normal app env such as `APP_NAME`, `APP_ENV`, `APP_DEBUG`, `LOG_CHANNEL`, DB credentials, RabbitMQ credentials, Redis host, or direct app ports | Service repo app env | `.env` | generated compose or generated shell files |
| Change one service's worker or scheduler shape, worker queues, tries, timeout or stop grace, or its pre-start jobs | Service contract | `deploy/service.yaml` `workloads` and `preDeployJobs` | `runtime/service.runtime.env` (render refuses those keys) or generated files |
| Change one service's runtime naming, image fallback, runtime toggles, PgBouncer mode, worker mode, alias defaults, or kit-consumed fallbacks | Service repo runtime contract | `runtime/service.runtime.env` | generated compose or generated shell files |
| Change runtime-kit pin, kit source, auto-fetch behavior, or sibling-kit preference | Service repo bootstrap contract | `runtime/runtime-kit.env` and copied `scripts/runtime/*.sh` when needed | generated wrappers |
| Change secret bundle shape or secret source env names | Service repo secret contract | `runtime/secret-files.env` | generated secret helper scripts |
| Add service-only env lines for app, worker, or scheduler | Service repo runtime extras | `runtime/env.*.extra` | generated compose |
| Add service-specific DB provisioning logic | Service repo DB-stage hooks | `runtime/hooks/{before-provision,after-provision-admin,after-provision-db}/*` | generated `scripts/docker/*.sh` |
| Run an extra step before or after migration | The application, exposed as a contract job | an artisan command plus a `deploy/service.yaml` `preDeployJobs` entry; an app-stage hook may only `exec` that job | free-form logic in `runtime/hooks/{before,after}-migrate/*` |
| Change generated compose structure, generated shell behavior, generated Octane or PgBouncer files, render or validate logic, the generated Vector config, the PID watchdog, or copied helper scripts for all services | Shared runtime kit | sibling `service-runtime-kit` repo | generated outputs in the service repo |
| Change a service's GitLab CI pipeline: build, label, smoke, release, handoff | Shared CI kit | `service-ci-kit`, then the include `ref:` in every consumer's thin `.gitlab-ci.yml`, or `scripts/service-ci-kit.ref` without that include; follow `ci-kit-governance.md` | `service-runtime-kit`, generated runtime files, or the installed `scripts/manual-release.*` wrappers |
| Change Helm, Kubernetes, or OpenShift deployment behavior | Deployment repository | the `deploy` repository only; `service-ci-kit` has no cluster jobs | `service-ci-kit`, `service-runtime-kit`, or generated runtime files |

## Practical Examples

### Edit the service repo contract or `.env`

Use service-owned files when the request is already supported by configuration.

Examples:

- `Expose the app on another host port for this service.`
- `Disable app host publishing by setting the variable APP_PORT_ENV names to null.`
- `Run this service without PgBouncer by setting pgbouncer_mode=off.`
- `Use LOG_CHANNEL=stderr in this service so Docker logs are visible.`
- `Rename the queue consumed by this service worker.` (in `deploy/service.yaml`)
- `Add one more worker-only env line.`
- `Run extra SQL or shell logic before or after DB provisioning.`

### Edit the sibling `service-runtime-kit` repo

Use the kit repo when the request changes the generator itself or the copied bootstrap support shared by many repos.

Examples:

- `Add another generated helper script for every service.`
- `Change how generated RabbitMQ bootstrap works.`
- `Teach the renderer a new runtime contract variable.`
- `Change how render validates required .env values.`
- `Seed runtime starter files into every adopted service.`

### Route away to deployment tooling

Do not push deployment concerns into local runtime generation.

Examples:

- `Mount a Kubernetes secret into the app pod.`
- `Change Helm values or templates.`
- `Adjust GitLab pipeline deploy jobs.`
- `Change OpenShift deployment strategy or RBAC.`

## Mandatory Regenerate Workflow

After any service-owned runtime change:

```bash
bash scripts/runtime/render-runtime.sh
bash scripts/runtime/validate-runtime.sh
```

For a shared runtime-kit change, follow `SKILL.md` "Working Method", which owns that sequence including the pre-commit secret check.

## Bootstrap Troubleshooting

If the service wrappers cannot locate the kit, use one of the supported sources instead of patching generated files by hand.

Supported sources, in practice:

1. `SERVICE_RUNTIME_KIT_DIR`
2. `./.service-runtime-kit`
3. `../service-runtime-kit`
4. archive download based on `runtime/runtime-kit.env`

Current shared behavior detail:

- when `SERVICE_RUNTIME_KIT_PREFER_SHARED_PARENT=true`, a valid sibling `../service-runtime-kit` wins over a repo-local `.service-runtime-kit` cache; confirm which one the wrapper resolved rather than assuming

## Ownership Reminder

If another tool or agent points you at a generated runtime file first, stop and re-route the task through the ownership model above.
