# Notification Service Contract (Cross-Service)

Use this reference for notification ownership, OTP, manual and system campaigns, and producer integration.

## Current ownership: `auth` is the notification service (owner decision 2026-11-13)

Until the owner re-plans it, the `auth` service owns notification delivery for the fleet: `auth` = auth +
profile + notif. It runs the SMS (Magfa, Mediana) and Bale (Safir) provider adapters, the OTP channel fan-out
and fallback, and the admin messaging surface (`/api/v3/admin/messaging`, a multi-channel back-office API; the
`/admin/sms/campaigns` routes, `SMS_CAMPAIGN_*` codes and `auth.sms.*` purposes were removed in auth contract 9.0.0). The `notification` and `notif` repositories stay paused
(`05-scope-service-modes-and-auth-routing.md`); do not route new delivery work to them. A new channel, a
back-office send API, or a producer integration is designed and built in `auth`, with its contract pack in
`auth/docs/contracts/auth`. Splitting notification out of `auth` is a possible later re-plan, not current work;
the Milestone 1 priority is completing the rest of the fleet. The `notification.commands` ingress below
describes the paused repository and is `reserved` until then. Provider mechanics: `33-outbound-messaging-provider-contract.md`.

## Auth notification lanes

- Keep OTP on its dedicated highest-priority queue and worker capacity. Protect OTP from campaign
  backlog and provider contention.
- Use the same Auth campaign model for manual and system campaigns. Share audience snapshots,
  lifecycle, delivery workers and ledger, cancellation, and reporting through `/api/v3/admin/messaging`.
  A system campaign automates authorized preparation and confirmation through the same lifecycle.
  Preserve manual campaign approval, step-up, and channel fan-out.

## System campaigns

- Onboard each source as a campaign type on one versioned Auth-owned producer contract.
  Validate the producer, allowed campaign type, project, actor, scope and template data.
  The producer supplies a stable idempotency key for the source action and the actor who initiated
  it. Record that actor as campaign creator and record the producer separately for audit.
  Creator attribution grants no permission. Authorize campaign visibility and controls within the
  existing campaign permissions and project scope.
- The producer supplies the business scope or source reference. Auth resolves eligible recipients
  and contact addresses, deduplicates requests and delivery attempts, and enforces the requested
  policy. For News, use the publication scope and send no expanded list of user IDs or contacts.
- Auth owns a versioned template per type. Accept allowlisted business variables instead of
  editable text for system campaigns. For News, Auth renders the recipient name, publication title,
  and an approved detail link. Keep the template identity and variables available for both
  rendered text and provider template code with structured variables.
- Use Auth-owned policy to map a campaign type or validated tag to scheduling priority.
  Producer-supplied metadata grants no priority override. Verify the selected queue and provider
  admission behavior under load before claiming that the priority works.
- Auth authorizes cancelling an individual campaign and disabling a type for a project.
  Enforce type disablement at admission and before calling a provider, and audit both controls
  in Auth. Keep outcomes from already-started provider calls visible in campaign reporting.
  Re-enabling a type does not automatically replay suppressed or historical work.

### News is the first system campaign target

- Require explicit opt-in for News publication notifications. Seeds, drafts and publications
  without opt-in create no delivery work. Once opted in, the default is Bale then Magfa SMS. The other choices
  are Bale only and Magfa SMS only.
- Only Bale then Magfa can fall back. Attempt Magfa at most once and only if the recipient has no
  Bale account or a Bale failure is classified as definitively eligible. Reconcile an uncertain
  outcome before a subsequent attempt for the same recipient delivery. Provider outcome classes are in
  [the outbound provider contract](33-outbound-messaging-provider-contract.md).
- Content, Set and Course updates and Comment replies are reserved future integrations. Before
  onboarding one, review its trigger, audience policy and template on the same Auth path.
- This is the approved target. The isolated News notification pilot does not implement or authorize
  shared activation of this contract. Take the producer schema and compatibility rules from the
  Auth contract pack and the broker names from [the broker registry](23-queue-and-exchange-registry.md).
  Wait for the approved artifacts before integrating a producer. Keep real sending disabled until
  separately approved.

## Paused `notification` repository contract

Use the following sections only for the paused service's existing contract and reserved plans.
The `notification` repository owns `<repo>/docs/async-contracts.md` and
`<repo>/docs/list_of_channels.md`. Its source wins disagreements about that historical interface.
The command ingress is implemented there. Per-producer onboarding, the audience-resolution bridge,
and the evaluated Notification Core, Realtime Hub, Delivery Workers and Queue/Broker split remain
reserved. The ingress below is reserved for fleet use. The historical payload uses lowercase
snake_case, including nested objects, because PHP `json_decode` is case-sensitive.

### Roles

- Producer service: publishes RabbitMQ commands to notification instead of calling it over business
  HTTP (`auth`, `content`, `comment`, `ticket`, `wa`, `entitlement-api`, `assessment`, watchtime,
  future services).
- Notification service (the canonical **Notification Core** in the platform architecture): consumes
  commands and performs delivery/storage/user-projection work, with receipt-based deduplication.
  Online fan-out (Realtime Hub) and per-channel Delivery Workers are evaluated components, not yet a
  fixed contract.
- Audience-resolution authority: for access-derived audiences, `entitlement-api` expands an object
  audience into explicit recipients; it owns the `notif.*` audience queues described below.

### Canonical command ingress (authoritative)

- The exchange, the dead-letter exchange, every ingress queue, and every routing key are registered in
  [the broker registry](23-queue-and-exchange-registry.md). Read the topology there; this file owns the envelope and the payloads
  that travel through it, and the successor-service status of `notif` is recorded there too.
- Ingress queue connection: `rabbitmq_ingress`. Receipts table: `rabbitmq_command_receipts`.
- Producers publish to `notification.commands` with the matching routing key; the broker publish
  acknowledgement is the synchronous success boundary. A producer never treats an unacknowledged publish as
  success.
- Publish timeout, retry budget, and what a producer does when the broker is unreachable — the durable
  outbox path, and the `notification: required` versus `notification: deferred` route classification that
  decides whether the user-facing operation fails — are owned by
  `22-failure-load-and-deprecation-contract.md`. Read it before writing a producer.

### Canonical command envelope (every command message)

A JSON object with snake_case keys everywhere, including nested objects (load-bearing: the consumer is
PHP with case-sensitive `json_decode`, so a capitalized nested key silently drops data):

| Field              | Required    | Notes                                                                                                     |
|--------------------|-------------|-----------------------------------------------------------------------------------------------------------|
| `message_id`       | yes         | UUIDv7; the logical message id, not the broker delivery                                                   |
| `message_type`     | yes         | canonical fully-qualified family (e.g. `notification.command.sms.send_message.v1`); legacy alias `family` |
| `message_version`  | yes         | positive int; inferred from the `.vN` suffix if omitted                                                   |
| `occurred_at`      | yes         | RFC3339; defaults to now if omitted                                                                       |
| `producer_service` | yes         | stable `services.name` value; legacy aliases `service_name` / `service_id`                                |
| `correlation_id`   | recommended | tracing id; defaults to `message_id` when omitted                                                         |
| `causation_id`     | optional    | parent id for fan-out debugging                                                                           |
| `idempotency_key`  | yes         | legacy alias `dedupe_key`                                                                                 |
| `payload`          | yes         | plain JSON object — never a serialized Laravel job                                                        |

- Idempotency: ingress deduplicates by `message_id` and by `(message_type, idempotency_key)`; duplicate
  deliveries increment a counter and do not re-run the business action.
- Compatibility aliases (`family`, `dedupe_key`, `service_id`/`service_name`) are deprecated as of
  2026-07-25 and are removed at the earlier of two triggers: the change that onboards the first first-party
  producer to `notification.commands`, or 2026-12-31. No producer may emit an alias after that point, and no
  new producer may emit one now. Every producer in the matrix below is still `reserved`, so no first-party
  producer emits an alias today and the 0-day `reserved` window in
  `22-failure-load-and-deprecation-contract.md` applies. The onboarding change removes the alias handling
  from the consumer in the same commit.
- The command envelope is NOT project-scoped. Targeting is by explicit recipients in the payload, not
  by a `project_id` field.

### Command families (payload shapes)

- `notification.command.sms.send_message.v1` — `{ message, users: [{ id, mobile }], provider_public_id? }`.
- `notification.command.sms.send_pattern.v1` —
  `{ pattern_code, user: { id, mobile }, pattern_values: [{ key, value }], provider_public_id? }` (exactly one target
  user; `pattern_values` keys must match the stored pattern).
- `notification.command.notification.store.v1` — `{ owner_id, message_public_id }` (`producer_service` becomes the
  stored `service_id`).
- `notification.command.user_projection.upsert.v1` — `{ user_id, first_name, last_name, mobile, national_code }`;
  `user_id` carries the canonical Auth UUIDv7 from reference `25`, never a producer's private numeric key.
  This is the canonical path for any service to keep notification's user projection (and ownership) resolvable.

### Recipient model (current) vs channel addressing (reserved)

- Current/implemented: explicit recipients in the payload (`users[]` or `user`).
- Channel/audience addressing is a notification-owned concept tracked in
  `notification/docs/list_of_channels.md` and is NOT part of the implemented command contract today.
  Mirror of the current channel inventory (do not emit channels that are not in that source):
    - auth: `p:<project_id>:user#<user_id>`, `p:<project_id>:ostan#<ostan_id>`,
      `p:<project_id>:shahrestan#<shahrestan_id>`, `p:<project_id>:bakhsh#<bakhsh_id>`,
      `p:<project_id>:shahr#<shahr_id>`, `p:<project_id>:shobe#<shobe_id>`
    - content: `p:<project_id>:course#<course_id>`, `p:<project_id>:set#<set_id>`,
      `p:<project_id>:content#<content_id>` (the content channel applies when a user has access only to
      that content)
    - Status: reserved/planning. When channel addressing is implemented, update this section and the
      notification channel document in the same change.

### Audience-resolution handshake (entitlement-api)

`entitlement-api` owns/declares the `notif.*` queues registered in
[the broker registry](23-queue-and-exchange-registry.md). They resolve access-derived object audiences
to explicit recipients using the entitlement envelope below (snake_case,
`schema_version`/`command_id`/`project_id`), separate from notification command ingress.

- `notif.retrieve_users` (consumed by the entitlement `expansion-worker`): `schema_version`,
  `command_id`, `project_id` (UUIDv7), `notification_id`?, `target_type`, `object_type`
  (`course`|`set`|`content`), `content_id`?/`set_id`?/`course_id`?, `need_mobile`, `requested_at`.
- `notif.expand_users` (published by entitlement; consumed by the audience/expansion provider):
  `schema_version`, `command_id`, `project_id`, `notification_id`?, `principal_type`, `principal_key`,
  `need_mobile`, `reason` (`{ type, ref }`).
- `notif.recipient_chunks` (published by entitlement): `schema_version`, `command_id`, `project_id`,
  `notification_id`?, `chunk_no`, `users[]` of `{ user_id, mobile?, reason { type, ref },
  source_grant_revision_id }`.

Lowercase `reason` is `{ type, ref }`; source: entitlement-api
`<repo>/docs/api/internal-api.md`. Reserved gap: bridging resolved recipient chunks into
`notification.command.sms.*` commands is not built yet, and the notification consumer of these chunks
is reserved. These messages are an interim, not-yet-converged shape: they do not carry correlation
(`request_id`/`trace_id`) or `producer` attribution, and must gain those fields before any production
consumer is wired. The contract-complete envelope is `notification.commands` (which carries
`correlation_id`).

### Per-service notification matrix

| Service                | Runtime | Direction                                   | Contract                                                  | Status                                                                   |
|------------------------|---------|---------------------------------------------|-----------------------------------------------------------|--------------------------------------------------------------------------|
| `entitlement-api` | Go      | audience resolution                         | entitlement-owned `notif.*` queues                        | entitlement side implemented; bridge to `notification.commands` reserved |
| `auth`                 | Laravel | producer                                    | `notification.commands` (e.g. `sms.send_pattern` for OTP) | reserved — define payloads at onboarding                                 |
| `content`              | Laravel | producer                                    | `notification.commands`                                   | reserved                                                                 |
| `comment`              | Laravel | producer                                    | `notification.commands`                                   | reserved                                                                 |
| `ticket`               | Laravel | producer                                    | `notification.commands`                                   | reserved                                                                 |
| `assessment`           | Laravel | producer                                    | `notification.commands`                                   | reserved                                                                 |
| `wa`                   | Go      | producer                                    | `notification.commands`                                   | reserved                                                                 |
| watchtime              | Laravel | producer                                    | `notification.commands`                                   | reserved                                                                 |

Every service that owns users must also publish `user_projection.upsert.v1`, so notification can resolve
ownership. A service that owns users and does not publish it leaves notification unable to attribute a
stored message, which surfaces as a silent delivery failure rather than an error.

### Language-specific rules

- Laravel producers (majority): publish the canonical envelope with snake_case keys; `payload` is plain
  JSON, never a serialized Laravel job; consumers read with case-sensitive `json_decode`. Pair with
  `/alaa-async-messaging` and `/alaa-laravel-job-rabbitmq`.
- Go producers: every message struct must carry explicit
  snake_case `json:"..."` tags, including nested value objects; an untagged nested struct serializes
  capitalized and breaks the case-sensitive consumer. Pair with `/alaa-golang`.

### Anti-patterns

- Capitalized or Go-default JSON keys in any notification or `notif.*` message.
- Inventing queues/exchanges or a bespoke envelope instead of `notification.commands` plus the
  canonical envelope, or declaring a queue whose name is not registered in
  [the broker registry](23-queue-and-exchange-registry.md).
- Sending serialized Laravel jobs across repositories.
- Using RabbitMQ as a synchronous query/RPC layer for notification reads.
- Starting new internal business HTTP integrations with notification.
- Omitting `message_id` or `idempotency_key`.
- Leaking or logging recipient PII (`mobile`) beyond what a command needs.

## Companion routing

- `/alaa-async-messaging` and `/alaa-laravel-job-rabbitmq` for producer queue/worker design.
- `/alaa-golang` for the Go producer message structs and tags.
- `/alaa-observability-soc` for `correlation_id` / `causation_id` tracing.
- `/alaa-repo-docs` when documenting producer integration or notification runbooks.

## Sources of truth

- `docs/high-level-Alaa-system-artitecture.md` — shared canonical platform architecture (symlinked into
  each repo); defines the evaluated Notification Core / Realtime Hub / Delivery Workers / Queue-Broker
  model and the gateway trust boundary.
- `notification/docs/async-contracts.md` — authoritative for the command ingress and envelope.
- `notification/docs/list_of_channels.md` — channel inventory.
- entitlement-api `<repo>/docs/api/internal-api.md` — the entitlement-owned `notif.*` audience messages.
