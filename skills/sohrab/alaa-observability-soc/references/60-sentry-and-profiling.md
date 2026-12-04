# Sentry and Profiling

Load when the task enables, tunes, or reviews Sentry, or turns profiling on or off.

Verified shared Sentry names and values, and the configuration authority, are in
`alaa-services-contract references/21-alaa-platform-observability-directive.md`; it defines no fleet browser env defaults.
The target repository's approved frontend configuration owns its browser keys, and the frontend owner selects SDKs
against pinned runtime versions and current official documentation. PHP package choices remain with the PHP owners.
Sample rates and their ceilings are in
`30-quantitative-budgets.md`. This file owns the role split, the gates, and the reasons.

## The role split

SigNoz is the operational source of truth for service health: traces, logs, metrics, dashboards, alerts, and
cross-signal correlation. Sentry is a focused application-exception and developer-workflow tool: grouping, stack traces,
first-seen and regression detection, release health, frontend source maps and debug IDs, issue ownership, and developer
notification.

## Optional direct SDK telemetry

Direct Sentry SDK logs and traces are optional alongside application -> Vector -> Collector. Both paths may run
simultaneously and deliver duplicate logs and traces; no duplication approval is required. Direct delivery adds no filtering
or data-inspection gate; the platform privacy invariant still binds. In sensitive environments, operators disable direct
Sentry logs and traces while retaining Sentry exceptions and the Vector/Collector path.

## Exception coverage gates

- Exceptions are observable with Sentry absent, disabled, or unreachable. The platform path always records the exception
  on the active span and emits a structured error log carrying the correlation fields, exception type, safe message, and
  route or operation, and exports both over OTLP.
- Sentry is never the only exception path, and platform metrics and traces are never sent only to Sentry.
- Sentry logs and traces do not replace the platform pipeline.

Reason the exception-coverage requirement is a gate rather than a preference: an unhandled exception is by definition
unhandled, and the cases that matter most — a crash at boot, a worker dying, a panic outside any request — often have no
active span at all.
Those never reach the Collector on their own, which is why a dedicated capture path stays in place.

## Can Sentry be just an OTLP destination behind the Collector?

No, and the reason is specific. Dated 2026-07; version-sensitive, re-check `90-source-map.md` before restating.

- Sentry ingests OTLP for traces and logs through the Collector. That path is open beta and single-project by default;
  routing several customers or services into separate projects needs the Collector's routing connector.
- OTLP does not carry errors to Sentry. Only the Sentry SDK captures backend exceptions and links them to the trace, and
  error grouping, first-seen and regression detection, source maps and debug IDs, and release health all depend on the
  SDK.
- Therefore the SDK stays. Removing it to make Sentry a pure OTLP sink silently ends exception grouping while leaving the
  integration looking connected, which is the worst kind of regression: the dashboards still render.

## Sentry configuration gates

- Real DSNs are never committed. A browser DSN is a public event-submission address, not a secret read or admin credential;
  publicity still permits event-injection abuse and never authorizes arbitrary destinations or payloads. Auth and
  source-map upload tokens stay secret. Release and environment are injected by the build or deploy, never hardcoded, because a
  Sentry issue with the wrong release attribution sends the regression hunt to the wrong commit.
- Default-PII sending stays off unless an approved written data policy says otherwise. Select the setting from the
  installed SDK version's official documentation; option names change across major versions. Scrub exception events
  with the SDK's before-send hook before transport. Check other enabled signal types' own scrub hooks; an exception
  hook proves no log, span, replay or breadcrumb coverage by itself.
- On a long-lived runtime — Octane, a resident worker, any process reused across requests — Sentry scope and context are
  reset per request or per job, and no request-scoped state lives in a static or a singleton without an explicit reset
  path. Leaked scope attributes one customer's error to another customer's user, which is a data-protection incident,
  not a cosmetic bug.
- Source-map or release upload tokens live in CI secrets.

Validation before calling a Sentry integration done: outbound connectivity confirmed; one controlled test exception sent
from a non-production environment and observed arriving with the expected environment and release; sensitive fields
(under the fleet data policy below, the fields it removes) confirmed absent from the received event; trace and profile rates confirmed at the intended values; and the platform
OTLP path confirmed still carrying exceptions with Sentry disabled.

## Fleet Sentry data policy: `auth`, `content`, `comment`

This is the approved written data policy the default-PII gate above requires, for these three services only.
Conformance: `alaa-services-contract references/95-fleet-conformance.md`.

**Owner ruling, 2026-12-04.** Sentry data is not over-stripped: it carries enough to debug and prove a failure. Only
`SENTRY_SANITIZATION_ENABLED` makes it stricter. Of personal identifiers, only mobile numbers and person names
may be sent. `auth`'s 2026-11-13 national-code mismatch event is an exception; the `auth` repository owner owns it.

For these three services and these allowed fields only, the policy overrides the platform invariant and the phone
derivative in `80-review-gates.md`, "masked or minimized" in
`alaa-services-contract references/21-alaa-platform-observability-directive.md`, and "adds no filtering" above: the
policy's filtering applies to direct delivery too.

**Owner ruling, 2026-12-04 (capture timing).** Option B, recorded on `alaa-l8ffe.9`; applies to `auth`, `content`,
and `comment`. For a publish failure, Sentry raises one issue per `[code, message_type]` per outage episode. A
confirmed publish of that type ends the episode, so the next failure raises a new one. Unroutable and
misconfigured-publisher failures are captured at once. The broker-outage threshold is each service's own.

**Engineering choice under the 2026-12-04 data ruling above.** Each item is explicitly changeable without a new ruling:

- The SDK's default-PII option stays off. The service sends each allowed field explicitly.
- **Default mode** (`SENTRY_SANITIZATION_ENABLED` unset or false) sends: log body and attributes, exception message
  and stack, breadcrumbs, event and transaction data, codes, `message_type`, resource and request ids, mobile
  numbers, and person names. Stack frame variables are dropped.
- **Strict mode** (`SENTRY_SANITIZATION_ENABLED` explicitly true) sends only the service's closed allow-list
  projections, which also remove mobile numbers and person names.
- **Removed in both modes**, except the `auth` event above, which keeps its fields in both modes: every value on the never-write list in
  `alaa-services-contract references/21-alaa-platform-observability-directive.md`; every other personal or sensitive
  class: national code, email, IP address, postal address and postal code, birth date, card number or PAN, IBAN;
  password, secret, token, API, private and signing keys, cookie, session, `Authorization` and `Bearer`, OTP,
  verification, TOTP and recovery codes, raw `X-Access`, full JWT, TOTP secret, `otpauth_uri`, URL userinfo, the
  `X-Location-*` user location and school headers, the raw incoming `baggage` request header, and
  request body (including query bindings and PostgreSQL `DETAIL` rows in exception messages). Match by key name, with
  camelCase split, and by value pattern, Persian and Arabic digits included.
- The redact-when-unclear rule in `80-review-gates.md` stays in force. The scrub hooks fail closed.

## Profiling

Profiles answer why code is expensive. Enable profiling only when trace and metric evidence has already localised a real
performance problem, the runtime and storage cost is acceptable, and the data sensitivity has been checked — a profile
captures stack and sometimes argument context, so it is subject to the same privacy invariant as every other signal.

Gates:

- Profiling starts disabled. Rates and ceilings are in `30-quantitative-budgets.md`.
- Enabling it requires a named owner, a documented rollback switch, a stated cost expectation, and a retention period
  from `40-alerting-slo-retention.md`.
- Continuous profiling is not a fleet minimum. Reach for it on CPU or memory contention, tail latency with no visible
  slow span, allocator pressure, or a long-lived worker whose cost grows over time.
- Where the task changes a hot path rather than only observing it, pair the runtime's performance skill; this skill
  decides whether the profile may be collected, not how to make the code faster.
- A long-lived PHP worker (Octane, a queue worker, any process reused across requests) that enables Sentry profiling
  never uses the SDK's default per-transaction profiler. That default creates one Excimer profiler, and so one OS
  thread, per sampled transaction; the threads accumulate until the worker exhausts the container PID limit. Use one
  process-wide profiler through the SDK's `profiler_factory` option (auth, comment-service) or the SDK's continuous
  profiler (content).
- Before such a worker ships with profiling on, the repository's thread-bound proof script shows the worker's
  thread count staying bounded under repeated profiled requests (`scripts/smoke/profiler-thread-bound.sh` in auth and
  comment-service, `scripts/proof/check-profiler-threads.sh` in content). A repository without one adds it first.
- The runtime's PID watchdog is a backstop, never the fix. `alaa-services-contract`
  `references/15-deployment-and-runtime-contract.md` owns the watchdog; its
  `references/20-operational-and-observability-contract.md` owns the saturation event's name and fields. The event
  reaches Sentry only when the service enables Sentry logs, so alert on it from the platform log pipeline.
