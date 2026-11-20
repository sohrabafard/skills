## Adding a new request-time-authorized route

Prepare contracts before exposing the route; enforcement before its permission
rule and tuples exist fails closed for everyone.

In `authz-openfga` (canonical model and contracts):
1. Confirm the target **type** and final **`can_*`** relation exist. For new ones,
   add/upload the model, re-pin `OPENFGA_AUTHORIZATION_MODEL_ID` and bump
   `OPENFGA_MODEL_LABEL` for both the `reflector` generation and `authz-sidecar`.
2. Add the `endpoint_category` + `target_type` -> `final_permission` rule to
   `<repo>/platform/openfga/contracts/endpoint-permissions.yaml`; the category must
   match the gateway.

In `entitlement-api`:
3. Ensure the API commits projection tasks and its `reflector` role writes that scope type's
   grant/deny tuples (its per-scope managed-relation set). Without tuples, every
   `can_*` check returns `allowed: false`.

`entitlement-api`, `authz-sidecar`: import reviewed bundles;
verify canonical equality/shared pins before exposure. API runtime model SHA must
match its validated manifest; follow `<repo>/docs/contracts/importer-provenance.md`
migration/admission gates. Compatible consumer versions may differ.

In `gateway` (the route surface):
4. Add an entry to `authzRouteGroups` in `charts/gateway/values.yaml`, the one place
   route groups are defined (the overlays define none): `name`, `enabled: true`,
   `enforcer: sidecar`, `method`, `publicPathPattern`, an anchored `publicPathRegex`
   that captures the resource id, `captures`, `endpointCategory` (matching step 2),
   and `identityMode`. A `set` target also captures `parentCourseId`; a `content` target
   captures `parentCourseId` and `parentSetId` (`20-gateway-route-and-object-id.md`).
5. For `canonical_from_param`: get `captures` right. The chart renders the route
   groups' patterns and captures into `GATEWAY_AUTHZ_ROUTE_CAPTURES`, and the generic
   Lua extractor `extract_public_path_context` in `haproxy/lua/authz-sidecar.lua` reads
   the id through that rule; no per-route Lua branch exists. A missing or wrong capture
   is the most common reason a new canonical route fails with
   `AUTHZ_REQUEST_CONTEXT_INVALID`.
6. If the target type is new, add its tag to `RESOURCE_TAGS` in the same Lua file (for
   example `assessment = "asm"`) so the object id can be built.
7. Confirm the trusted headers the sidecar needs are in `authzSidecar.requestHeaderAllowlist`.
8. Validate: render the chart and run the gateway authz smoke harness; verify the
   store/model pins match across the `reflector` and `authz-sidecar`.

A `comment_service_bundle`-style route skips steps 5-6 but must be a supported
normalization target in the contract.
