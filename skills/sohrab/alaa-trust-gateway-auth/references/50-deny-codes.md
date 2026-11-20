# Deny codes at the trust boundary

Read this file when you are choosing the code a deny carries, translating a gateway
error name into a service contract, or reconciling two services that deny the same
thing differently.

The response envelope, the field set inside it, and the platform-wide error-code
taxonomy are owned by `/alaa-services-contract`
`references/10-core-service-contract.md`. What this file owns is which code applies
to which trust-boundary failure and what it maps from.

## Three rules that decide most cases

1. **The `code` in the API response and the `code` in the deny log are byte
   identical.** A service may keep internal policy labels, but the outward code and
   the logged code never diverge, because the log is how an incident is joined to a
   report and a rename in one place breaks that join silently.
2. **One canonical code per failure class across services.** When a service
   translates a gateway denial, it preserves the semantic code rather than inventing
   a synonym. Two names for one class means an alert matches half the fleet.
3. **The code set is append-only.** Add a code; never repurpose one. A caller that
   branches on a code branches on its old meaning until it is redeployed.

Never put a raw token, a full JWT payload, a secret, key material or a stack trace
in a response or a log. Keep `message` short, user-facing and free of verifier
internals, and keep `meta` small and safe — a claim name such as `pid`, a header
name such as `X-User-Mobile`, a purpose string.

## Canonical codes

The token rows, `AUTH_MISSING_TOKEN` through `AUTH_MISSING_REQUIRED_CLAIM`, are the
canonical service-side names. The gateway itself answers with the wire codes under
"Gateway wire codes" below, on a protected route only. On a public path a missing
or failing bearer is not a deny; `references/10-verification-and-ingress.md` ("A
public path takes an optional bearer") owns that case.

| Code | HTTP | Applies when |
|---|---|---|
| `AUTH_MISSING_TOKEN` | 401 | a protected route carries no usable bearer token |
| `AUTH_INVALID_TOKEN` | 401 | the token exists but cannot be accepted, and no narrower reason may be exposed |
| `AUTH_TOKEN_EXPIRED` | 401 | the token is expired |
| `AUTH_TOKEN_NOT_YET_VALID` | 401 | `nbf` is in the future |
| `AUTH_INVALID_SIGNATURE` | 401 | signature verification failed; the gateway promotes this class to higher-severity logging |
| `AUTH_DISALLOWED_ALG` | 401 | the JWT algorithm is not on the allow-list |
| `AUTH_BAD_ISSUER` | 401 | the issuer is invalid for this verifier |
| `AUTH_BAD_AUDIENCE` | 401 | the audience is invalid for this verifier |
| `AUTH_MISSING_REQUIRED_CLAIM` | 401 | a required claim is absent; `meta.claim` names it |
| `AUTH_CONTEXT_MISSING` | 401 or 403 by service policy | the service expected trusted gateway context and did not receive enough of it |
| `AUTH_ACCESS_HEADER_MISSING` | 401 | `X-Access` was expected and is missing or blank |
| `AUTH_ACCESS_BITMAP_INVALID` | 401 | `X-Access` is present but not a valid unpadded base64url bitmap, or maps to no known permission for this service |
| `AUTH_ROLE_RESOLUTION_FAILED` | 401 | permission context decoded but no internal role or tier could be derived |
| `AUTH_MOBILE_HEADER_MISSING` | 401 | configuration requires `X-User-Mobile` and it is missing or blank |
| `AUTH_MOBILE_HEADER_INVALID` | 422 | `X-User-Mobile` is present and malformed |
| `AUTH_NAME_OR_LOCATION_HEADER_INVALID` | 400 | a trusted name or location header violates the compact contract |
| `AUTH_NAME_OR_LOCATION_HEADER_REQUIRED` | 400 | a route that deliberately requires trusted identity headers did not receive one |
| `SESSION_EXPIRED` | 401 | auth: a refresh finds no usable session (`references/60-auth-service-v3-contract.md`), or a live-token route's `X-Access-Token-Id` is missing or names an unknown, revoked, expired or another user's token (`references/30-fail-closed-cases.md` case 9) |
| `TOTP_REQUIRED` | 403 | auth: a step-up guard on an auth route finds no enabled factor for the actor |
| `TOTP_FRESH_LOGIN_REQUIRED` | 403 | auth: TOTP enroll or confirm on a session whose SMS-OTP login is not fresh or cannot be dated (`references/30-fail-closed-cases.md` case 10) |
| `TOTP_ALREADY_ENABLED` | 409 | auth: TOTP enrolment while a factor is enabled; nothing changes |
| `TOTP_ADMIN_RESET_FORBIDDEN` | 403 | auth: an admin TOTP reset refused by peer protection; the conditions are in auth `docs/contracts/auth/endpoints/admin-public/50-admin-totp-reset.md` |
| `TENANT_CONTEXT_MISSING` | 400 on an HTTP route, or 401/403 by service policy | a tenant-safe operation has no trusted tenant context |
| `TENANT_CONTEXT_MISMATCH` | 403 | trusted tenant context and the requested target do not match |
| `TENANT_CONTEXT_INVALID` | 403 | a client-supplied tenant selector conflicts with trusted context, or a tenant-override attempt was detected |
| `AUTH_CONTEXT_INVALID` | 401 | a present trusted context header (`X-Admin-Scopes`) violates its compact contract (kit owner decision) |

Auth rows verified on 2026-10-20 in auth `app/Enums/ApiErrorCode.php`,
`app/Exceptions/Security/TotpLifecycleException.php` and the middleware named in
cases 9 and 10. The `TOTP_REQUIRED` row was re-read on 2026-11-16 at auth `caa45fed`.

For `AUTHZ_DENIED` and dependency-failure mappings, read
`alaa-services-contract references/26-request-time-authorization-openfga/40-decision-and-enforcement.md`.
For `TOTP_STEP_UP_REQUIRED`, its status and `meta.purpose`, and for which route
emits `TOTP_REQUIRED`, `TOTP_UNAVAILABLE` or `TOTP_FEATURE_DISABLED`, read
`alaa-services-contract references/32-auth-totp-and-step-up-contract.md`.
Those owner rows are not redefined here. `AUTH_CONTEXT_MISSING` in the sidecar's gateway-facing
decision table is scoped to that hop's missing trusted context; it does not override the downstream
service policy above or its compatibility procedure below.

## Gateway wire codes

What the gateway returns today on a protected route, in verification order. Every row
is `401`; the body's `code` and the log's `code` field carry the wire code, and the
log's `jwt_err_type` carries the log name. Read on 2026-11-20 in gateway
`<repo>/docs/error-code-registry.md`, which owns the list, and
`<repo>/charts/gateway/templates/configmap.yaml`. A service that logs or surfaces
the same class in its own contract uses the canonical code in the last column.

| Gateway log name | Gateway wire code | Canonical code |
|---|---|---|
| `missing_token` | `MISSING_TOKEN` | `AUTH_MISSING_TOKEN` |
| `disallowed_alg` | `DISALLOWED_ALG` | `AUTH_DISALLOWED_ALG` |
| `invalid_signature` | `INVALID_SIGNATURE` | `AUTH_INVALID_SIGNATURE` |
| `verify_error` | `VERIFY_ERROR` | `AUTH_INVALID_TOKEN` |
| `invalid_token_type` (a TOTP step-up proof sent as the bearer) | `INVALID_TOKEN_TYPE` | `AUTH_INVALID_TOKEN` |
| `missing_exp` | `MISSING_EXP` | `AUTH_INVALID_TOKEN` |
| `expired` | `EXPIRED` | `AUTH_TOKEN_EXPIRED` |
| `not_yet_valid` | `NOT_YET_VALID` | `AUTH_TOKEN_NOT_YET_VALID` |
| `bad_issuer` | `BAD_ISSUER` | `AUTH_BAD_ISSUER` |
| `bad_audience` | `BAD_AUDIENCE` | `AUTH_BAD_AUDIENCE` |
| `missing_claim_<claim>` | `MISSING_CLAIM_<CLAIM>` (`MISSING_CLAIM_PID`, `MISSING_CLAIM_SUB`); `meta.claim` names it | `AUTH_MISSING_REQUIRED_CLAIM` |
| `invalid_claim_sub` (a present `sub` that is not an exact lowercase hyphenated UUIDv7) | `AUTH_INVALID_TOKEN`; `meta.claim` is `sub` | `AUTH_INVALID_TOKEN` |
| `invalid_role_claim` (a present `rol` that is not a canonical bounded JSON array) | `INVALID_ROLE_CLAIM` | `AUTH_INVALID_TOKEN` |

`INVALID_TOKEN_TYPE` and `INVALID_ROLE_CLAIM` map to `AUTH_INVALID_TOKEN` under that
row's definition: no narrower canonical code exists for them.

A request-time authorization `403` also carries a closed denial reason class in
`error.meta.reason_class`. `alaa-services-contract`
`references/26-request-time-authorization-openfga/40-decision-and-enforcement.md` owns the
classes and the sidecar header they come from; `references/10-core-service-contract.md`
owns the `meta` rule.

The gateway also records a `totp_proof_status` field — `validated`,
`invalid_signature`, `expired`, `context_mismatch` and similar — for SOC visibility.
It does not change the request's status, and it has no canonical service-side
translation because the request was not denied at the gateway.

**Do not collapse a downstream header-validation failure into a gateway verifier
failure.** `AUTH_ACCESS_BITMAP_INVALID` and `AUTH_ROLE_RESOLUTION_FAILED` happen
after gateway verification, inside the service's normalization layer, and an
incident that confuses the two sends an operator to the wrong repository.

## Async transport

For an accept-then-validate service, the public transport contract and the internal
auth result stay separate. Once `202` has been returned, the canonical code appears
in logs, metrics, dead-letter reasons and audit events, and no later public auth
response is sent.

## Adopting these codes in an existing service

A new or changed service adopts these codes directly. An existing service with a
deployed response contract migrates additively: add the canonical code to logs
first, then align the response payload in a version the callers were told about.
Do not break a deployed response contract to reach uniformity.
