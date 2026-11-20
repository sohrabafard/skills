# Compact claims, the header projection, sentinels, and step-up headers

Read this file when you are deciding which claim a value travels in, which header
it arrives as, what an absent value looks like on the wire, or which step-up
headers a service is allowed to read.

The **set** of trusted header names is frozen and owned by `alaa-services-contract`
`references/30-trusted-ingress-and-laravel-contract.md`. If that file and this one
ever disagree about a name, that file wins and this one is the defect. What this
skill owns is the projection below — which verified claim becomes which header —
and the trust rules attached to it.

## The claim set

Standard claims are unchanged: `aud`, `jti`, `iat`, `nbf`, `exp`, `sub`, `scopes`.

Custom compact claims are `m`, `prm`, `rol`, `prv`, `av`, `pid`, `loc`, `fn`, `ln`, `asc`.

| Claim | Meaning | Projected to |
|---|---|---|
| `pid` | public project boundary, UUIDv7 | `X-Project-Id` |
| `sub` | canonical Auth user UUIDv7 | existing `X-User-Id` |
| `m` | mobile | `X-User-Mobile` |
| `prm` | permission bitmap | `X-Access` |
| `rol` | canonical role-name array, issuance-time snapshot | `X-User-Roles` |
| `prv` | permission catalog version | **not forwarded** |
| `av` | authorization version | **not forwarded** |
| `jti` | access-token id | `X-Access-Token-Id` |
| `aud` | token audience | `X-TOKEN-CLIENT-ID` |
| `iat` | issued at | `X-TOKEN-ISSUED-AT` |
| `nbf` | not before | `X-TOKEN-NOT-BEFORE` |
| `exp` | expires at | `X-TOKEN-EXPIRES-AT` |
| `scopes` | token scopes | `X-USER-SCOPES` |
| `fn` | first name | `X-User-Fname` |
| `ln` | last name | `X-User-Lname` |
| `loc.o` | ostan | `X-Location-Ostan` |
| `loc.sr` | shahrestan | `X-Location-Shahrestan` |
| `loc.b` | bakhsh | `X-Location-Bakhsh` |
| `loc.sh` | shahr | `X-Location-Shahr` |
| `loc.br` | shobe | `X-Location-Shobe` |
| `loc.sc` | school | `X-Location-School` |
| `asc` | admin report scopes | `X-Admin-Scopes` |

The five token-metadata headers (`X-TOKEN-CLIENT-ID`, `X-TOKEN-ISSUED-AT`, `X-TOKEN-NOT-BEFORE`,
`X-TOKEN-EXPIRES-AT`, `X-USER-SCOPES`) are registered trusted headers: any service that needs one may read
it (owner ruling, 2026-11-20). They inform; `X-Access` still decides authorization.

`asc` is a JSON array of at most 32 entries. The entry `{}` covers the whole project. Every other entry
is a chain that starts at `o` and continues through `sr`, `b` and `sh` as a contiguous prefix. Only a
chain that reaches `sh` may add exactly one of `br` or `sc`. Every id is a positive integer. The gateway
emits canonical compact JSON: keys in the order `o`, `sr`, `b`, `sh`, then `br` or `sc`, with no
whitespace. An absent claim, an empty array or an out-of-contract value produces no header, and the
gateway never rejects the request for it (owner, 2026-11-14; gateway `c0230d4`, hardened `3527962`;
deployment not confirmed). `references/40-downstream-normalization.md` owns what a service does with
the header.

For a report read, the caller's own `X-Location-*` attributes data and never widens or selects report
rows. The request-time sidecar's use of location as an OpenFGA membership input is unchanged:
`/alaa-services-contract` `references/26-request-time-authorization-openfga/30-sidecar-and-openfga-check.md`.

Auth issues its existing `users.uuidv7` as `sub`; after verification the gateway
projects that same value into the existing `X-User-Id`. Do not add a second
permanent user claim or header, resolve UUIDs remotely per request, or treat UUID
possession as authorization. The canonical shape and Auth bootstrap source belong
to `/alaa-services-contract` reference `25`; its temporary first-release exception
belongs to reference `22`.

This is the only projection table in this skill. A second copy would drift, and it
already did: an earlier revision listed the forwarded surface in two places and one
of them omitted `X-User-Roles`, which is how a frozen, sanitized header comes to
look optional to an agent auditing a sanitize list.

`prv` and `av` are never forwarded as headers. They are invalidation and
diagnostics metadata for `prm`. The single sanctioned reader outside the gateway is
the frontend SDK's unverified decoder reading the client's own token to derive UI
hints, and that read is never an authorization decision, never becomes a header,
and never invalidates a session when it yields no permissions. The consumer rules
are owned by `/alaa-permission-generator`
`references/typescript-consumer.md`.

Auth is the only runtime issuer of `prm`, `prv` and `av`.

## Worked example of a verified access token

The UUID value below is illustrative, not the pinned Auth bootstrap UUID.

```json
{
  "aud": ["3"],
  "jti": "01JQ8Q7QW6YJ7M9X4D3P2K1H8N",
  "iat": 1775296800,
  "nbf": 1775296800,
  "exp": 1775300400,
  "sub": "0190f7d8-f840-7a85-9a89-e3f61052f840",
  "scopes": [],
  "prm": "AAABgQ",
  "prv": 1,
  "av": 2,
  "rol": ["school_admin", "teacher"],
  "m": "09123456789",
  "pid": "018f7d8f-8cb0-7a85-9a89-e3f61052f840",
  "loc": {
    "o": 8,
    "sr": 257,
    "b": 12,
    "sh": 2576,
    "br": 12354,
    "sc": 9988
  },
  "fn": "Sohrab",
  "ln": "Aboozarkhanifard"
}
```

`rol` is present in this example deliberately. New and refreshed access tokens
carry it, including `[]` for a user with no roles. A present `rol` is a compact
JSON array of at most 16 unique, bytewise-sorted canonical role names matching
`^[a-z][a-z0-9_]{0,47}$`, serialising to at most 1024 bytes; the gateway rejects a
present invalid claim before forwarding and injects only the normalized array. An
absent `rol` is handled in `references/30-fail-closed-cases.md`, case 4.

## Null sentinels

Auth emits a sentinel rather than omitting a compact field, so the shape of the
claim set stays stable across users:

- `0` means the source value was null for a location id.
- The empty string means the source value was null for a name field.

**Gateway rule.** The gateway never forwards a sentinel. It injects an
`X-Location-*` header only for a positive `loc` value, and a name header only for
a non-empty `fn` or `ln`, so a sentinel arrives as an absent header (gateway
`<repo>/charts/gateway/templates/configmap.yaml`, the `jwt_claim_positive_*` rules,
verified 2026-11-14). It never invents a value that is not in the verified claims.
An absent claim also produces no header; the gateway does not substitute a sentinel.

WA ingest stores each injected `X-Location-*` level as trusted scope on the row,
and stores none on a guest batch (owner ruling 2026-11-14;
`references/10-verification-and-ingress.md`, "WA ingest").

Consequence: `authz-sidecar` requires all six `X-Location-*` headers, so a token
with any zero location level is refused on every sidecar-protected route.
`/alaa-services-contract` `references/26-request-time-authorization-openfga/30-sidecar-and-openfga-check.md`
owns that rule.

**Service rule.** Convert absence, and either sentinel when it arrives by a path
other than the gateway, once at ingress into the shape the repository uses for
absence. Raw sentinel handling spread across policies, controllers and
repositories is how `0` ends up saved as a real school id.

## Identifier forms on the wire

- `X-Location-*` carries a decimal integer. It is never an encoded value.
- `X-User-Id` and `X-Project-Id` carry the canonical lowercase hyphenated UUIDv7 text
  of `sub` and `pid`, unchanged.
- Crockford Base32 appears only in OpenFGA object ids. `authz-sidecar` converts when
  it builds the OpenFGA object. The gateway's claim-to-header projection and every
  backend service that reads trusted headers never encode or decode Crockford.
- `NEEDS_CONFIRMATION`: the gateway Lua also encodes the project and resource
  segments when it builds `X-Authz-Canonical-Object-Id`
  (`<gateway>/haproxy/lua/authz-sidecar.lua`, `build_canonical_object`; re-read 2026-11-20). The
  sidecar re-encodes `X-Project-Id` and refuses a mismatching segment. The owner
  stated on 2026-11-11 that only the sidecar converts.
- Each id's form in every layer, and every encoder, is owned by
  `/alaa-services-contract` `references/31-cross-service-identifier-stability.md`
  ("Identifier form per layer").

## What the gateway may and may not fabricate

- The gateway injects a header only from a claim it verified in the token it just
  checked.
- The gateway injects only claims that are present. An absent optional claim
  produces no header rather than an empty one, because an empty header and an
  absent header decide differently in most parsers and only one of them is the
  contract.
- The gateway does not derive tenant from hostname, path prefix, request body or
  query string. A service behind it may read a body field or a query parameter on a
  route that admits tokenless requests; `references/10-verification-and-ingress.md`
  states when, and states that the gateway still reads neither.
- The gateway does not decode `prm` and does not consume any service's generated
  permission map. It projects the claim and stops.
- Where the gateway deletes `Authorization`: `references/10-verification-and-ingress.md`.
- `X-Request-ID` is preserved when the client sent one and generated otherwise. It
  is correlation only and is neither an auth nor a tenant header.
- Client address and forwarding headers: `alaa-services-contract references/30-trusted-ingress-and-laravel-contract.md`
  owns the rule. The client address is never a trust input.

## TOTP step-up headers

A service takes a step-up decision from exactly three headers. The gateway sets one
more, the advisory `X-TOTP-PROOF-REJECTED`, which a service may read only to choose
a message; `alaa-services-contract references/32-auth-totp-and-step-up-contract.md`
owns it. Reading any other `X-TOTP-*` name leaves that name off the sanitize list,
and an unsanitized header is forgeable by any public client.

None of the four headers carries the Auth feature flag or the user's enrollment
state. The same reference owns which service enforces step-up on a route, and which
TOTP codes only Auth emits.

| Header | Set by | Carries |
|---|---|---|
| `X-TOTP-PURPOSE` | gateway, only on full validity | the proof's `purpose` claim, verbatim |
| `X-TOTP-VERIFIED-UNTIL` | gateway | the proof `exp` as **Unix epoch seconds** |
| `X-TOTP-PROOF-ID` | gateway | the proof `jti`, a UUID |

- **The presence of all three is the observable that stands in for every gateway
  check**, because the gateway injects them only when signature, algorithm
  allow-list, `typ`, `aud`, `iss`, required-claim completeness, `exp`/`nbf` with
  clock skew, and the binding of the proof's `sub` and `pid` to the already-verified
  access token all passed.
- **Compare `X-TOTP-PURPOSE` exactly, with no normalization, to the purpose the
  operation requires before allowing the operation**, because the gateway forwards a proof issued for one operation to
  every other operation unchanged, and only this comparison keeps them apart.
- **Read `X-TOTP-VERIFIED-UNTIL` as integer Unix epoch seconds and reject the request when
  that instant is past**, because the response body carries the same instant as an
  ISO 8601 string and a parser written against the body reads the header wrong.
- **`X-TOTP-PROOF-ID` is the `jti` and is the correlation key in audit records.** A
  service that needs one-shot semantics records consumed `jti` values itself,
  because the gateway enforces no single-use rule and holds no replay table; the
  proof is reusable until its own `exp`, exactly like an access token.
- **Never accept a step-up header from a public client.** The gateway deletes all
  three and sweeps every inbound `x-totp-*` except the public carrier, so any value
  a service sees arrived from the gateway.
- **The raw proof travels only in `X-TOTP-Proof`, and only from a public client to
  the gateway**, which consumes and deletes it. No service receives the token and
  no service verifies a proof signature itself.
- **No service other than auth validates a raw TOTP code or a recovery code**,
  because doing so needs the user's TOTP secret and widens that secret's blast
  radius from one service to every service.

The proof lifetime defaults to 300 seconds.

The claim set of the proof token, the step-up response body, the purpose-naming
rules, the client-side proof-cache rules, the two enforcement paths and the
prerequisites of a new step-up route are owned by `/alaa-services-contract` `references/32-auth-totp-and-step-up-contract.md`.
Denial behaviour for every step-up failure is in
`references/30-fail-closed-cases.md`.

The gateway checks that the proof's `purpose` claim is present and forwards it
verbatim. It compares the claim to nothing, because it holds no list of
step-up-required routes. Read on 2026-11-16 at gateway `1042fd4`,
`<repo>/docs/totp-proof-gateway-contract.md:49,55`.
