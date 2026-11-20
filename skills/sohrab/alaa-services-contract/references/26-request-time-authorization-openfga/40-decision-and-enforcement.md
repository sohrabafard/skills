### 5. Decision back to the gateway, then enforcement

| Sidecar status | Decision code (examples) | Gateway action | Event |
|---|---|---|---|
| `204` | `AUTHZ_ALLOWED` | copy allow-only `X-Authz-*` metadata downstream, forward to backend | `http.request.completed` |
| `403` | `AUTHZ_DENIED`, `AUTHZ_TARGET_RULE_MISMATCH`, `AUTHZ_LOCATION_CONTRADICTORY` | gateway-owned `403`, backend not called | `authz.denied` |
| `401` | `AUTH_CONTEXT_MISSING` (sidecar missing trusted identity context) | gateway-owned `401` for this hop | `auth.context.invalid` |
| `400` | `AUTHZ_REQUEST_CONTEXT_INVALID`, `AUTHZ_ENDPOINT_CATEGORY_INVALID`, `AUTHZ_OBJECT_ID_INVALID`, `AUTHZ_NORMALIZATION_FAILED`, `AUTH_NAME_OR_LOCATION_HEADER_REQUIRED`, `AUTH_NAME_OR_LOCATION_HEADER_INVALID` | gateway-owned `400` | `input.validation.failed` |
| `503` | `AUTHZ_SERVICE_TIMEOUT`, `AUTHZ_SERVICE_UNAVAILABLE`, `AUTHZ_STORE_NOT_PINNED`, `AUTHZ_MODEL_NOT_PINNED`, `AUTHZ_LOCATION_TOPOLOGY_DEFECT` | gateway-owned `503` | `http.request.failed` |
| `503` | `REQUEST_SHED` with `Retry-After: 1` (a decision beyond the sidecar's concurrent-decision bound, refused before any engine call) | fail closed, backend not called; the gateway's public code and event for this case are not verified here | `22-failure-load-and-deprecation-contract.md` owns shed semantics |

`alaa-trust-gateway-auth references/50-deny-codes.md` owns the `AUTH_CONTEXT_MISSING` definition;
the row above scopes its status to this sidecar/gateway hop, not every downstream service policy.
These are the static wire mappings. Verify gateway executable configuration and observed output before
claiming deployed behavior. An unmapped malformed checker response remains denied; stop for the owner's
public-code decision rather than invent a mapping.

On a committed `403`, the sidecar sends `X-Authz-Denial-Reason-Class`. The set is closed:
`PROFILE_LOCATION_CONTRADICTORY` for `AUTHZ_LOCATION_CONTRADICTORY`, and the generic `ACCESS_DENIED` for every
other denial (`authz-sidecar: internal/decision/engine.go`, `denialReasonClass`). The gateway accepts that class only on `403` with a unique
matching decision code and a unique class header. Otherwise the gateway emits the generic class.
The gateway strips client-supplied copies and places the class only in [`error.meta.reason_class`](../10-core-service-contract.md#the-meta-content-rule).
The header is never copied to the client or backend, and does not affect authorization.
The full internal decision reason remains in operator telemetry.

On allow the sidecar returns exactly these headers: `X-Authz-Decision-Id`,
`X-Authz-Decision-Code`, `X-Authz-Model-Id`, `X-Authz-Model-Label`, `X-Authz-Allow-Reason`,
`X-Authz-Allow-Modifiers`, and a base64url `X-Authz-Decision-Artifact`.

A backend reads the allow-side `X-Authz-*` headers only to log them, and enforces its own business
authorization independently. `/alaa-security-review` owns the general rule that allow-side authorization
metadata is never an authorization input, and the review trigger for a change that would make it one; this
file owns the exact header names above and the fact that they arrive on allow only.
