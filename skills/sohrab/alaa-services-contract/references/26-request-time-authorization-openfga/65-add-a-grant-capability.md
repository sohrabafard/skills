## Adding a grantable capability

Use this file when a new kind of access must become grantable, or when you change
what an existing grant gives. `60-add-a-protected-route.md` owns the other case: an
existing permission on a new route.

### Vocabulary

- **Capability**: what a grant gives on an object, for example viewing or preview.
- **Effect**: `allow` or `deny`. It is independent of the capability.
- **Grant**: recipient, object, capability, effect, validity and reason. `allow` and
  `deny` are the two effects of one capability, never two kinds of grant. Validity is the
  half-open window `[valid_from, valid_until)`: the start is inclusive and the end exclusive.
- **Final permission**: the `can_*` relation a route checks.

Access to learning objects comes from grants only. A role never gives it;
`28-backend-permission-authorization-and-role-freeze.md` owns the role rule.

### Where each part lives

A capability is live only when every row that applies is done. Work top to bottom:
a writer that runs before its model relation exists writes tuples the model rejects,
and a route that checks before any tuple exists denies everyone.

| Order | Repository | Owns | Change for a new capability |
|---|---|---|---|
| 1 | `authz-openfga` | The model and the endpoint-permission rules | Add `grant_<capability>` on every object type that accepts it. Add `deny_<capability>` only when a deny is offered. Feed the relations into the `can_*` they decide, with the same inheritance from the parent object and from `project` that the sibling capabilities use. Edit the model modules, never the assembled file, regenerate the assembled model and the bootstrap copy with the repository's own scripts, add model tests, then upload and re-pin as `50-permission-mapping-and-pins.md` states. |
| 2 | `entitlement-api` | Recording a grant and writing its tuples | One registry entry per capability, effect and object type, naming the model relations that entry writes. Requests, storage, reads, history and the projection fact carry capability and effect as two fields. No code path may branch on a capability name. |
| 3 | `authz-sidecar`, `gateway` | Checking a final permission on a route | Nothing when the capability feeds an existing `can_*`. When a route must check a new `can_*`, add the endpoint rule and follow `60-add-a-protected-route.md`. |
| 4 | Consumers | Offering and reflecting the capability | The client offers it in the grant flow and renders each state a user can be in (holds one capability and lacks another). An analytics consumer states which capabilities count as access in its metrics. |

A new capability needs no coarse permission key: granting it is the same act as
granting any access. Add a key only when the owner wants that grant separately
permissioned, and allocate it through `/alaa-permission-generator`.

### Rules

- An unsupported pair of capability and effect is refused by the registry with one
  stable error code. Never special-case a capability in code to refuse it.
- A registry entry whose relation is missing from the model is a defect. The writer's
  tests walk the registry against the model and fail on it.
- Denying viewing writes `deny_access`, and every `can_*` on that object excludes
  `access_denied`. A viewing deny therefore removes every capability on the object,
  preview included. State this wherever the deny is offered.
- Preview has `grant_preview` and no deny relation. Viewing also gives preview, because
  `can_preview` includes `can_view`.
- A grant on the object type `project` reaches every course, set and content of that
  project through the model's `from project` inheritance.
  For Milestone 1 client target availability, see [Effective access and learner home](15-effective-access-and-learner-home.md).
- A registry entry names relations; the tuples stay revision based (subject, link and retire marker, with
  `same_project` on the link and `not_expired` on a temporary subject). `10-model-and-tuple-flow.md` owns
  that shape.
- A grant to a location is one grant whose recipient is the location. Membership is
  resolved at check time from the request's location context
  (`30-sidecar-and-openfga-check.md`, *Location context*); nothing is expanded per user.

### Source owners

- Model: authz-openfga `<repo>/platform/openfga/modules/*.fga` listed in `<repo>/platform/openfga/fga.mod`; `<repo>/platform/openfga/model.fga`
  is assembled from them by `<repo>/scripts/openfga/assemble_model.py`.
- Denial reason class: the sidecar answers it in the `X-Authz-Denial-Reason-Class` header; the gateway puts it in the
  403 body as `error.meta.reason_class`.
- Endpoint rules: authz-openfga `<repo>/platform/openfga/contracts/endpoint-permissions.yaml`.
- Registry and grant contract: entitlement-api, its contract pack under `<repo>/docs/contracts/`.
- Route groups and the Lua extractor: `60-add-a-protected-route.md`.

`95-fleet-conformance.md` records which of these each repository satisfies today.
