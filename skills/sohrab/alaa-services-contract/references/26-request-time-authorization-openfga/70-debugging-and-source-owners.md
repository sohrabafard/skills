## Debugging an authz decision

Work the path in order. The structured logs make this fast because every hop shares
`X-Request-Id` and `traceparent`.

1. **Read the gateway access log** for the request. Check `endpoint_category`,
   `canonical_object_id`, `sidecar_status`, and `sidecar_decision_code`. The decision
   code usually names the problem outright.
2. **`400 AUTHZ_OBJECT_ID_INVALID` / `AUTHZ_REQUEST_CONTEXT_INVALID`:** the gateway
   built a bad or empty object id, or sent no valid parent. Suspect a wrong or missing
   capture (`resourceId`, `parentCourseId`, `parentSetId`) in the route group, a wrong
   `publicPathRegex`, or a missing resource tag. The Lua extractor is generic and reads the
   rendered captures; it has no per-route branch. Check `canonical_object_id` in the log —
   empty or malformed confirms it.
3. **`400 AUTHZ_ENDPOINT_CATEGORY_INVALID`:** the gateway's `endpointCategory` does not
   exist in `endpoint-permissions.yaml`. Gateway and the imported contract disagree on the name.
4. **`403 AUTHZ_TARGET_RULE_MISMATCH`:** the category exists but has no rule for that
   target type. Add the target rule to the contract.
5. **`403 AUTHZ_DENIED`:** the contract resolved a `can_*`, but OpenFGA said no. This
   is a write-path question: does the expected grant reach the object? Reproduce the
   `check` against OpenFGA with the same contextual tuples and `current_time`. Then read
   `<object>` for its `grant_*` link, follow it to the revision, and read that revision's
   `subject` and `retired` tuples; no tuple runs from the user to the object
   (`10-model-and-tuple-flow.md`). The legacy
   `entitlement-platform` Postman `openfga-runtime` group is historical; its
   extracted destination is unconfirmed. If the tuple
   is missing, look at the `entitlement-api` `reflector` (did the task arrive, and what outcome row did it record?) and
   `entitlement-api` (was the grant actually created?).
6. **`401 AUTH_CONTEXT_MISSING`:** identity did not reach the sidecar. The JWT/trusted
   header step upstream is the suspect, not authorization.
7. **`503 AUTHZ_*`:** a dependency or pin failure. `STORE_NOT_PINNED` /
   `MODEL_NOT_PINNED` mean env config; `SERVICE_TIMEOUT` / `SERVICE_UNAVAILABLE` mean
   OpenFGA or the sidecar is unreachable. The gateway fails closed here by design.
8. **Allowed but the backend still rejects:** that is backend business authorization,
   not this layer. The allow-side `X-Authz-*` headers are not an authorization input.

Cross-check the sidecar's own `authz decision` log line (`relation`, `object`,
`allowed`, `cache_status`, `authorization_model_id`) and confirm the
`authorization_model_id` matches the model that actually holds your tuples — a stale
pin is a subtle cause of "the tuple exists but the check still denies."

## Anti-patterns

- Calling OpenFGA, `authz-sidecar`, or `entitlement-spoa` directly from a frontend or a
  normal backend. Only the gateway calls the sidecar; only the sidecar checks OpenFGA;
  only the `entitlement-api` `reflector` role writes tuples.
  Approved exception (owner decisions D-AP-12 and D-CT-6, 2026-10-31; `entitlement-projector` retired
  2026-11-01; Beads `alaa-vfwc`): the in-service `reflector` role of `entitlement-api` is the only holder of an
  OpenFGA credential outside the sidecar (the sidecar checks, the reflector writes) and the only tuple writer. It is not a request path. Every other backend still never calls
  OpenFGA.
- Checking a `grant_*` or `deny_*` relation at request time instead of a `can_*`.
- Adding a gateway route group before the permission rule and tuples exist.
- Adding a `canonical_from_param` route group without its captures: `resourceId`, and the parent ids a
  `set` or `content` target requires.
- Treating allow-side `X-Authz-*` headers as authorization input in a backend.
- Letting the `reflector` generation store and model and `authz-sidecar` drift onto different model ids.

## Source of truth

- Gateway executable edge authority: `<repo>/charts/gateway/values.yaml`,
  `<repo>/charts/gateway/templates/configmap.yaml`, `<repo>/haproxy/lua/authz-sidecar.lua`;
  diagrams: `<repo>/docs/authz-openfga-flow.md`.
- Business truth/events: entitlement-api `<repo>/docs/api/event-contracts.md`.
- Projection and tuple writing: entitlement-api `<repo>/docs/contracts/` (rule projection) and its `reflector` role.
- Model/mapping: authz-openfga `<repo>/platform/openfga/contracts/authorization-contract.yaml`,
  `<repo>/platform/openfga/contracts/endpoint-permissions.yaml` and
  `<repo>/docs/architecture/06-domain-to-openfga-mapping.md`.
- Checker interface: authz-sidecar `<repo>/docs/integrations/gateway/authz-sidecar-contract.md`.
- Extraction ownership: entitlement-api `<repo>/docs/contracts/repository-extraction-v1.md`.
