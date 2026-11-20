# Source Map

Use this file when the service contract depends on standards, framework behavior, observability tooling, deployment tooling, or current platform docs.

## Source priority

1. Target repo truth: routes, controllers, middleware, resources, tests, config, Helm/Compose files, CI files, and current docs.
2. Ala platform skills that own the concern: this skill, `$alaa-trust-gateway-auth`, `$alaa-observability-soc`, `$alaa-docker-production`, `$caas-arvan-kuber`, `$alaa-gitlab-ci-cd`, and `$alaa-repo-docs`.
3. Official or primary standards and product docs:
   - W3C Trace Context: https://www.w3.org/TR/trace-context/
   - OpenTelemetry docs and specs: https://opentelemetry.io/docs/
   - OpenTelemetry semantic conventions: https://opentelemetry.io/docs/specs/semconv/
   - Prometheus docs: https://prometheus.io/docs/
   - SigNoz docs: https://signoz.io/docs/
   - Sentry docs: https://docs.sentry.io/
   - Laravel docs: https://laravel.com/docs
   - Docker docs: https://docs.docker.com/
   - Kubernetes docs: https://kubernetes.io/docs/
   - GitLab CI/CD docs: https://docs.gitlab.com/ci/
4. Community posts, StackOverflow answers, blog posts, or vendor blogs only for troubleshooting a concrete failure or filling a gap after official docs and repo truth are checked.

For an infrastructure service or delivery artifact, the owning repository's README and variable files outrank `16-infrastructure-services-and-delivery-artifacts.md` on a pin, a name, a status, a command, a step, or an exit code; for a delivery flow, the deploy repository's `<repo>/docs/architecture-guide.md` and its runbooks win.

## Freshness triggers

**2026-10-21 user identity policy source.** The approved canonical shape and bootstrap owner are recorded
in `25-end-to-end-flow-and-boundaries.md`; the temporary first-release exception is in
`22-failure-load-and-deprecation-contract.md`. Auth's source file is
`Auth <repo>/app/Support/Auth/BootstrapSuperAdmin.php` (`USER_UUIDV7`; the seeder aliases it). This ruling is not a downstream
runtime survey or migration proof; verify each consumer in its own repository before claiming adoption.

**2026-11-14 gateway and WA trust rulings source.** The WA route family is in
`25-end-to-end-flow-and-boundaries.md`; the dropped-bearer marker is in
`30-trusted-ingress-and-laravel-contract.md`; per-component status is in `95-fleet-conformance.md`. Sources read
on that date: gateway local commits `4de96f3`, `0ffc1e5`, `df5ba2d`, `52f9edd`; wa local commits `7c21e51`,
`8c64286`, `33722b0`; client local commit `aacf4adc` for the SDK's reaction to the marker. No deployed runtime
was observed.

Re-check official docs and target repo truth when the task mentions:

- latest, current, today, version bump, upgrade, security, deprecation, breaking change, or compatibility
- OpenTelemetry packages, semantic conventions, Collector pipelines, SigNoz, Sentry, Prometheus, or W3C trace propagation
- Laravel, Docker, Kubernetes, GitLab, Arvan, gateway, or shared `service-ci-kit` behavior
- new service names, route families, readiness shape, response envelopes, or trusted-header contracts

## Example and anti-pattern

Good: before changing `/metrics`, verify the service route, the Prometheus scrape path, the Collector/SigNoz route, and the exact metric names in the repo.

Bad: copying a blog's OpenTelemetry package list into a Laravel service without checking the repo's current runtime, Composer constraints, and this contract's Collector/SigNoz ownership.
