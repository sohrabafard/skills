# Queue And Exchange Registry

This file owns broker-name **grammar**, the exchange and queue **registry**, and service-owned topology
deployment. A service that needs to
talk to another service reads the registry to learn where to publish and what to bind, instead of reading
the other service's code.

What this file does not own:
- The **domain event envelope** — the field set inside an event message — is owned by
  `20-operational-and-observability-contract.md`.
- The **scope test** that decides whether the envelope binds at all — internal framework message versus
  inter-service message — is owned by the same file, under `Scope: which messages this envelope binds`.
  Read it before registering a queue, because the answer decides which envelope column below applies.
- The **notification command payloads**, the notification envelope aliases, and the per-producer matrix are
  owned by `27-notification-service-contract.md`.
- Prefetch values, acknowledgement mechanics, publisher confirms, and DLQ replay procedure are owned by
  `/alaa-async-messaging`. Publish timeout, retry budget, and the durable
  outbox path are owned by `22-failure-load-and-deprecation-contract.md`.
- That every consumer sets an explicit prefetch is owned by `22-failure-load-and-deprecation-contract.md`.

## Events and commands are different messages with different topologies

Two message kinds cross the broker, and confusing them is what produces a queue in the wrong repository.
Decide the kind first; the topology follows from it with no further choice.

**An event states a fact that already happened.** The producer does not know who listens, does not know how
many listeners there are, and its behaviour does not change when a listener is added or removed. An event
is published to the producer's own topic exchange `<service>.events`, and each consumer declares its own
queue and binds it. The producer declares no consumer queue, because a producer that declares one has
encoded a specific consumer's name into its own deployment and a second consumer cannot subscribe without
a producer change.

**A command requests work from a specific receiver.** The producer targets the versioned command
contract. The producer's local transaction can complete while the requested work is pending. Publish to
the receiver's `<service>.commands` exchange, or the isolated producer exchange registered for that command,
with the registered routing key. The receiver owns the
queue, work admission, retries, dead-lettering, and draining. A publisher confirm establishes broker
acceptance. The receiver owns the outcome of the requested work.

In the retired `notification` design, requesting an OTP pattern send was a command. The receiver owned
`notification.commands` and its queue `notification.command.sms.send_pattern.v1`, bound by the routing
key `sms.send_pattern.v1`. Use [the Auth notification contract](27-notification-service-contract.md) for
current notification ownership. The mirror case is an event: `auth.session.created.v1` states a fact
without naming a receiver.

How to tell them apart when the message looks like both: name the message out loud. A name in the past
tense describing something that is already true (`comment.comment.created.v1`) is an event. A name in the
imperative describing work not yet done (`sms.send_pattern.v1`) is a command. If the producer would have
to be changed when a listener is added, it is a command that has been mislabelled as an event.

Observable that decides which kind a message is: search the producing repository for the receiver's service
name. A publisher whose call site names one specific receiving service is publishing a command and must use
the command topology; a publisher whose call site names only its own exchange is publishing an event.

## Service-owned topology deployment

Each service owns an idempotent command for its RabbitMQ topology, declared in its service deploy contract
as the jobs `brokerTopology` and `brokerPolicyExport` so release retries converge: under `preDeployJobs` for
a Laravel service, under `operatorJobs` for a Go service. Command names and configuration keys are
service-owned. If the deploy schema cannot express a job, stop that integration and report its owner
and blocker; invent no field and claim no running job.

Expose ensure, verify, and policy-only admin export operations with an explicitly selected mode:

- `full`: configure/write/read permissions on the vhost plus the `policymaker` tag; create the owned
  exchanges, queues, bindings, and policies.
- `restricted`: no `policymaker`; create permitted objects and verify administrator-owned policies.
  Missing or drifted policies fail with their policy names. If management policy reads are unavailable,
  report policies as unverified and follow only an explicit service-owned exit contract. AMQP declarations
  or exit 0 never prove administrator policies match.

For Auth's restricted-mode unreadable-policy exception, read the
[Auth topology adoption snapshot](95-fleet-conformance.md).

Export only policies as RabbitMQ definitions JSON and equivalent `rabbitmqctl set_policy` commands;
include no credentials or other topology objects. Use one service-owned topology source for declarations,
verification, and export. Keep bounds in policies, not new queue arguments on existing lanes, to preserve
redeclaration compatibility.

## Vhost placement

Services support an operator-selected vhost. Deploy may put services together on a shared vhost,
including `/`, or give a service a dedicated vhost. The service connects to the configured vhost
using the supported connection URL or deployment inputs. Keep the default local vhost `/` unless
an operator chooses another one. Vhost placement does not add or change exchanges, queues, or
bindings. Declare those only for registered traffic and keep the same names and ownership on
either placement. When services share a vhost, grant each principal only the resources allowed
by its service contract. A service may hold more than one broker principal, for example a runtime user
and a topology user. No feature gets its own vhost or its own broker principal: a feature uses its
service's vhost and one of its service's existing broker connections. This adds no duty to change a
service's existing principals.

## Naming grammar

Exchange, queue and routing-key names are lowercase, use `.` as the segment separator, and use `_`
inside a segment. These names exclude hyphens because `auth-profile.events` and `auth.events` would
give one service two namespaces with ambiguous binding ownership. Vhost names are outside this grammar.

| Kind | Grammar | Exchange type | Example |
|---|---|---|---|
| Event exchange | `<service>.events` | `topic`, durable | `auth.events` |
| Command exchange | `<service>.commands` | `direct`, durable | `notification.commands` |
| Isolated producer command exchange | `<service>.<topic>.commands`, where `<topic>` is the first segment of the command family; only when another service publishes and `<service>.commands` carries the owner's internal lanes | `direct`, durable | `auth.system_campaign.commands` |
| Command dead-letter exchange | `<service>.commands.dlx` | `direct`, durable | `notification.commands.dlx` |
| Command queue | `<service>.command.<family>.v<major>` | — | `notification.command.sms.send_pattern.v1` |
| Event consumer queue | `<consumer-service>.<producer-service>.<purpose>` | — | `notif.auth.user_projection` |
| Event consumer dead-letter exchange | `<consumer-service>.<purpose>.dlx` | `direct`, durable | `wa.facts.dlx` |
| Service-internal work queue | `<service>.jobs.<lane>` | — | `auth.jobs.sms` |
| Retry queue | `<queue>.retry` | — | `notif.retrieve_users.retry` |
| Dead-letter queue | `<queue>.dlq` | — | `notif.retrieve_users.dlq` |

Routing keys:
- An event's routing key is the `message_type` value byte-for-byte, with no substitution.
  `20-operational-and-observability-contract.md` owns the field; this file owns its use as a routing key.
  Rewriting `.v1` to `.version-1`, `_` to `-`, or applying any other transformation is forbidden, because an
  operator holding a binding must be able to paste it into a code search and land on the producer.
- A command's routing key is the `<family>.v<major>` segment of its queue name — `sms.send_pattern.v1` for
  queue `notification.command.sms.send_pattern.v1`. The receiver's exchange is `direct`, so the routing key
  and the queue are one-to-one.
- A dead-letter routing key is the live routing key with `.failed` appended, on a `direct` DLX.

Two prohibitions with their positive replacements:
- Publishing to the AMQP default exchange (`""`) with a queue name as the routing key is forbidden. Publish
  to the owning exchange named above instead. The default exchange binds the producer to one consumer's
  queue name, so adding a second consumer requires a producer change.
- A shared exchange named `events`, or any exchange name that does not begin with an Ala service identity,
  is forbidden. Use `<service>.events`. One namespace shared by two producers means one over-broad binding
  pattern delivers another service's traffic to a consumer that cannot parse it.

Every consumer declares and verifies its dead-letter destination in the same change that declares the
queue. Use `<queue>.dlq` unless the exact service and queue pair is listed under
[Legacy queue naming exceptions](#legacy-queue-naming-exceptions). A queue without a dead-letter
target can redeliver a poison message indefinitely or drop it.

**A publisher binding that resolves to a log, a file, or a no-op sink outside an automated test is not a
publisher.** Its messages do not exist for any consumer while its own repository documentation says they do,
so every downstream service believes it is subscribed and receives silence. In every non-test environment
the publisher binding resolves to the broker publisher, and a service that publishes anything lists the
broker as a `required: true` check in `/api/ready`.

Observable that decides compliance for a declared topology: the exchange name, the binding pattern, and the
queue names appear in committed configuration or topology-declaration code in the owning repository; the
routing key passed at the publish call site is the same variable that carries `message_type` for an event,
or the constant matching the queue's `<family>.v<major>` segment for a command; and the publisher binding
resolves to a broker client rather than a logger.

**Register every service-internal work queue here.** Apply the naming grammar unless the exact service
and queue pair is listed under [Legacy queue naming exceptions](#legacy-queue-naming-exceptions). The
scope test in `20-operational-and-observability-contract.md` frees an internal message from the envelope; it
frees nothing from the name. Two services that both declare a queue called `events` or `default` on the same
vhost collide with each other regardless of what is inside the messages, and the collision surfaces as one
service consuming the other's jobs. Register the name; leave the body to the framework.

## Registering a queue before declaring it

A service may add a queue or an exchange whenever the rule above permits one. It registers the name in the
table below **before** the code that declares it merges. There is no informal path and no "add it later".

1. Add the row to the registry table with every column filled, including `Consumes`. A row whose consumer is
   unknown is a queue nobody drains, and an undrained durable queue grows until the broker refuses publishes
   for every service on the vhost.
2. Merge that row before or in the same change as the topology declaration. A name in code that is not in
   this table is a contract violation on the day it merges, not on the day someone notices.
3. Renaming or removing a registered name follows the deprecation procedure in
   `22-failure-load-and-deprecation-contract.md`; a queue name is a contract surface there.

Observable that decides compliance: for every exchange and queue name that appears in a repository's
committed topology declaration, configuration, or `.env.example`, a row with that exact name exists in the
table below. A name in a repository with no row here fails; a row here with no repository is either a `gap`
or `planned` row and says so in its `Status` column.

## Status vocabulary

Every row carries exactly one status, and each means one thing:
- `conforming` — the name exists in committed code or configuration and matches the grammar above.
- `non-conforming` — the name exists in committed code or configuration and does not match the grammar. The
  row names what it becomes.
- `accepted legacy naming` — an exact existing service and queue pair is recorded in
  [Legacy queue naming exceptions](#legacy-queue-naming-exceptions). The row names its follow-up.
- `gap` — the rule above requires this name to exist and no repository declares it. The row names the
  service that owes it.
- `planned` — a repository documents the name as future work in a committed design document, and no code
  declares it. A `planned` row is not a licence to bind to it.

## Registry: exchanges

| Exchange | Owning service | Kind | Purpose | Publishes | Consumes | Status |
|---|---|---|---|---|---|---|
| `auth.events` | `auth` | event, topic | `auth` domain facts: sessions, tokens, profile changes | `auth` | any service that binds | `conforming` (`auth: config/outbox.php`, `OUTBOX_EXCHANGE` in `.env.example`) |
| `content.events` | `content` | event, topic | `content` domain facts: course, set, content changes | `content` | any service that binds | `conforming` (`content: config/events.php`, `EVENT_EXCHANGE`) |
| `comment.events` | `comment` | event, topic | `comment` domain facts: comments, replies, likes, moderation | `comment` | any service that binds | `conforming` (`comment-service: config/events.php`, `COMMENT_EVENTS_EXCHANGE`) |
| `entitlement.events` | `entitlement-api` | event, topic | grant and entitlement facts | `entitlement-api` | any service that binds | `conforming` (`entitlement-api: internal/mq/events.go`; the grant reflection loop publishes to it) |
| `wa.facts.dlx` | `wa` | event consumer dead-letter, direct | dead-lettered deliveries of WA's four `wa.<producer>.facts` queues; each `.dlq` is bound with its own queue's live keys, because the broker dead-letters a rejected message under its original routing key and a multi-key event queue has no single `.failed` key | broker, through each live queue's `x-dead-letter-exchange` argument | operator replay | `conforming` (`wa: wa-api/internal/infrastructure/brokertopology/model.go`); the WA topology command declares it |
| `notification.commands` | `notification` | command, direct | the fleet's only cross-service ingress into `notification` | every producer service | `notification`; `notif` when it takes over a family | `conforming` |
| `notification.commands.dlx` | `notification` | command dead-letter, direct | dead-lettered commands from the queues below | broker on nack | operator replay | `conforming` |
| `projector.commands` (+ `projector.commands.dlx`) | `entitlement-api` | command, direct | rule projection tasks, routing key `rule_projection.task.v1`; the name keeps the retired projector prefix and is **live**: the in-service `reflector` consumes it (owner decision D-AP-12, 2026-10-31) | `entitlement-api` projection relay | `entitlement-api` `reflector` role | `conforming` (`entitlement-api: internal/mq/projection.go`); its `brokerTopology` operator job declares the topology |
| `auth.commands` | `auth` | command, direct | `auth`'s own SMS lane commands, routing key = lane queue name | `auth` SMS outbox relay (`sms:relay`) | `auth` lane workers | `conforming` in source for the SMS lanes (`<repo>/app/Enums/SmsQueue.php`, `<repo>/app/Services/Messaging/BrokerTopology.php`, `<repo>/app/Console/Commands/BrokerTopologyCommand.php`); deployment-job status is in the [Auth topology adoption snapshot](95-fleet-conformance.md) |
| `auth.system_campaign.commands` | `auth` | command, direct, durable | System Campaign registration, routing key `system_campaign.register.v1` | News as `news` | Auth System Campaign consumer | `planned` for shared deployment. See [ingress contract](#auth-system-campaign-ingress). |
| `auth.commands.dlx` | `auth` | command dead-letter, direct | dead-lettered SMS lane commands, routing key `<lane>.failed`; dead letters of the `sms` queue, routing key `sms.failed`; failed System Campaign registrations, routing key `system_campaign.register.v1.failed` | broker on nack, by policy | operator replay | `conforming` in source (`<repo>/app/Enums/SmsQueue.php`, `<repo>/app/Services/Messaging/BrokerTopology.php`, `<repo>/app/Console/Commands/BrokerTopologyCommand.php`); the command owns declarations and policies and runs as the `brokerTopology` pre-deploy job (`auth: deploy/service.yaml`); deployment proof is in the [Auth topology adoption snapshot](95-fleet-conformance.md) |
| `comment.commands` | `comment` | command, direct | refresh the project moderator roster | Auth scheduler, routing key `moderator_roster.refresh.v1` | Comment scheduler | `conforming` in source (`comment-service: app/Services/Messaging/BrokerTopology.php`) |
| `comment.commands.dlx` | `comment` | command dead-letter, direct | failed moderator roster refresh deliveries, routing key `moderator_roster.refresh.v1.failed` | broker from the roster refresh queue | operator inspection | `conforming` in source (`comment-service: app/Services/Messaging/BrokerTopology.php`) |
| `<service>.commands` for `content`, `wa`, and other services without a registered ingress | each service | command, direct | inbound work another service requires this service to do | the requesting service | the owning service | `gap` — services with command ingress have individual entries above |

Retired names, removed from this registry 2026-11-01. Never recreate, bind or consume them:
`entitlement.commands`, `entitlement.commands.dlx`, `entitlement.command.rule_projection.receipt.v1` and its `.dlq`
(receipt transport removed by owner decision D-CT-6, 2026-10-31); `entitlement.projector.work` and
`entitlement.reconciliation` with their `.retry` and `.dlq` legs (legacy path gone at AP-6 closure, D-AP-10;
`entitlement-api: internal/mq/topology.go:14-18` manages only `notif.retrieve_users`).

Today each service connects with one runtime broker user, and no feature adds a user of its own. Owner decision
D-AP-13, 2026-10-31: `entitlement-api` connects with one `RABBITMQ_URL` user for every role, and RabbitMQ TLS and credentials are the trust boundary. Registry rows
do not require a per-role user or `user_id` identity check except the publisher identity check in
[Auth System Campaign ingress](#auth-system-campaign-ingress). A service whose
runtime user only consumes adds one topology user for its topology job: `wa` runs as `wa`, which may
only read its four fact queues, and declares through `wa_topology`, which holds the `policymaker` tag.
Deploy owns the user table and each user's
configure, write and read patterns (`deploy: scripts/up-infra-local.sh`, `BROKER_USERS`).

## Registry: queues

| Queue | Owning service | Kind | Purpose | Publishes | Consumes | Status |
|---|---|---|---|---|---|---|
| `notification.command.sms.send_message.v1` | `notification` | command | free-text SMS dispatch | any producer, routing key `sms.send_message.v1` | `notification` | `conforming` (`config/queue.php:192-198`) |
| `notification.command.sms.send_pattern.v1` | `notification` | command | template/OTP SMS dispatch | any producer, routing key `sms.send_pattern.v1` | `notification` | `conforming` (`config/queue.php:203-209`) |
| `notification.command.notification.store.v1` | `notification` | command | store an in-app inbox message | any producer, routing key `notification.store.v1` | `notification` | `conforming` (`config/queue.php:214-220`); stays on `notification` and does not migrate to `notif` |
| `notification.command.user_projection.upsert.v1` | `notification` | command | keep notification's user projection resolvable | every service that owns users | `notification` | `conforming` (`config/queue.php:225-226`) |
| `notification.command.<family>.v1.dlq` for each of the four above | `notification` | dead-letter | failed commands, routing key `<family>.v1.failed` | broker | operator replay | `conforming` |
| `projector.command.rule_projection.task.v1` (+ `.dlq`) | `entitlement-api` | command | one rule projection task; **live**, consumed by the `reflector` role (`internal/mq/projection.go:19`) | `entitlement-api` projection relay | `entitlement-api` `reflector` role | `conforming`; replaces `entitlement.projector.work` |
| `comment.command.moderator_roster.refresh.v1` | `comment` | command | apply an authenticated project moderator roster, routing key `moderator_roster.refresh.v1` | Auth scheduler through `comment.commands` | Comment scheduler | `conforming` in source (`comment-service: app/Services/Messaging/BrokerTopology.php`) |
| `comment.command.moderator_roster.refresh.v1.dlq` | `comment` | dead-letter | retain bounded failed roster deliveries, routing key `moderator_roster.refresh.v1.failed` | broker through `comment.commands.dlx` | operator inspection | `conforming` in source (`comment-service: app/Services/Messaging/BrokerTopology.php`) |
| `notif.retrieve_users` (+ `.retry`, `.dlq`) | `entitlement-api` | command | resolve an object audience into recipients | requester unverified; no publisher in `entitlement-api` | `entitlement-api` `expansion-worker`; it writes `.retry` and `.dlq` itself | `conforming` (`entitlement-api: internal/mq/types.go:14`, `internal/workers/expansion_worker.go:262-309`) |
| `notif.expand_users` | unverified — `entitlement-api` only publishes and does not declare it; its doc names `notification` as declarer (`entitlement-api: docs/delivery-operators/20-local-bring-up.md:109`, doc only) | command | expand one group principal into users | `entitlement-api` `expansion-worker` (default `AUTH_EXPANSION_PROVIDER_MODE=queue`) | audience/expansion provider, unverified; no reply is read from the queue | `conforming` name (`entitlement-api: internal/mq/types.go:15`, `internal/mq/topology.go:14-20`); `.retry`/`.dlq` unverified |
| `notif.recipient_chunks` | unverified — same as `notif.expand_users` | command | deliver resolved recipient chunks | `entitlement-api` `expansion-worker`, only for a job carrying a `notification_id` | reserved — no consumer is wired | `conforming` name, undrained consumer (`entitlement-api: internal/mq/types.go:16`, `internal/expansion/service.go:576-582`); `.retry`/`.dlq` unverified |
| `auth.jobs.sms_otp` (+ `.dlq`) | `auth` | internal job | OTP and security-notice sends; lane policy `message-ttl` 900000 ms (owner decision 2026-10-21, F25), and `max-length` 100000 on the `.dlq` | `auth` through `auth.commands` | `auth` `worker-sms-otp` | `conforming` in source (`<repo>/app/Enums/SmsQueue.php`, `<repo>/app/Services/Messaging/BrokerTopology.php`); deployment-job status: [Auth topology adoption](95-fleet-conformance.md) |
| `auth.jobs.sms_bulk` (+ `.dlq`) | `auth` | internal job | admin campaign batches of at most 100 recipients; `max-length` 100000 on the `.dlq` (owner decision 2026-10-21, F25) | `auth` through `auth.commands` | `auth` `worker-sms-bulk` | `conforming` in source (`<repo>/app/Enums/SmsQueue.php`, `<repo>/app/Services/Messaging/BrokerTopology.php`); deployment-job status: [Auth topology adoption](95-fleet-conformance.md) |
| `auth.jobs.sms_control` (+ `.dlq`) | `auth` | internal job | campaign preparation, reconciliation lookups, delivery-status polls; `max-length` 100000 on the `.dlq` (owner decision 2026-10-21, F25) | `auth` through `auth.commands` | `auth` `worker-sms-control` | `conforming` in source (`<repo>/app/Enums/SmsQueue.php`, `<repo>/app/Services/Messaging/BrokerTopology.php`); deployment-job status: [Auth topology adoption](95-fleet-conformance.md) |
| `auth.jobs.sms_bale` (+ `.dlq`) | `auth` | internal job | Bale Safir sends, a bulkhead apart from the Magfa lanes; lane policy `message-ttl` 900000 ms (owner decision 2026-10-21, F25), and `max-length` 100000 on the `.dlq` | `auth` through `auth.commands` | `auth` `worker-sms-bale` | `conforming` in source (`<repo>/app/Enums/SmsQueue.php`, `<repo>/app/Services/Messaging/BrokerTopology.php`); the command declares both policies; deployment-job status: [Auth topology adoption](95-fleet-conformance.md) |
| `auth.command.system_campaign.register.v1` | `auth` | command, durable quorum | sole binding on `auth.system_campaign.commands`, routing key `system_campaign.register.v1` | News as `news` | Auth as `auth_app` | `planned` for shared deployment. See [ingress contract](#auth-system-campaign-ingress). |
| `auth.command.system_campaign.register.v1.dlq` | `auth` | dead-letter, durable quorum | binding on `auth.commands.dlx`, routing key `system_campaign.register.v1.failed` | broker from the live queue | operator inspection | `planned` for shared deployment. See [ingress contract](#auth-system-campaign-ingress). |
| `sms` (+ `.dlq`) | `auth` | internal job | `auth`'s default queue-driver queue; legacy Mediana jobs left from before the Magfa cutover each fail with `MEDIANA_DELIVERY_DISABLED`. `sms.dlq` binds `auth.commands.dlx` with routing key `sms.failed`; policy `max-length` 100000 on the `.dlq` (owner decision 2026-11-30) | `auth` `SyncLocationHierarchyFromCsvJob` | `auth` `worker-sms`; `sms.dlq` by operator replay | `accepted legacy naming` — see the exact pair and follow-up `alaa-vzkuf` below. No replacement is decided. Keep the existing publisher and worker scope. `<repo>/app/Services/Messaging/BrokerTopology.php` declares the sink |
| `comment.jobs.outbox` | `comment` | internal job | `comment`'s own outbox relay job | `comment` | `comment` | `gap` — the queue is named `comment-events` today (`comment-service: config/events.php`, `EVENT_QUEUE`) |
| `content.jobs.outbox` | `content` | internal job | `content`'s own outbox relay job | `content` | `content` | `gap` — the queue is named `content-events` today (`content: config/events.php`, `EVENT_QUEUE`) |
| `content.jobs.progress` | `content` | internal job | learner-progress processing | `content` | `content` | `gap` — the queue is named `progress` today (`content: .env.example`, `CONTENT_PROGRESS_QUEUE`) |
| `content.jobs.controlled_ops` | `content` | internal job | controlled-operations execution | `content` | `content` | `gap` — the queue is named `controlled-ops` today (`content: .env.example`, `CONTROLLED_OPS_QUEUE`) |
| `content.jobs.ratings` | `content` | internal job | rating aggregation sweep, kept apart so it never starves other jobs | `content` | `content` | `gap` — the queue is named `ratings` today (`content: config/ratings.php`, `RATING_QUEUE`) |
| `content.jobs.default` | `content` | internal job | unclassified Laravel jobs | `content` | `content` | `gap` — an active RabbitMQ `default` lane is unverified. The current RabbitMQ driver default is `content-events` (`<repo>/config/queue.php`). |
| `notification.jobs.sms` | `notification` | internal job | legacy `notifications.consume` work during the migration window | `notification` | `notification` | `gap` — the queue is named `sms` today (`config/queue.php:80`) |
| `notif.notification.command.sms.send_message.v1` | `notif` | command | `notif`'s shadow queue on the existing `notification.commands` exchange | any producer | `notif` | `planned` (`notif-service-go-architecture.md:255-262`) |
| `notif.notification.command.sms.send_pattern.v1` | `notif` | command | as above, cut over last because OTP failure hurts most | any producer | `notif` | `planned` |
| `notif.notification.command.user_projection.upsert.v1` | `notif` | command | as above, cut over first because risk is lowest | any producer | `notif` | `planned` |
| `notif.notification.command.user_projection.upsert.v2` | `notif` | command | project-scoped, location-aware projection | any producer | `notif` | `planned` |
| `notif.notification.command.news.broadcast.v1` | `notif` | command | news broadcast dispatch | `news` | `notif` | `planned` |
| `notif.notification.command.news.broadcast_cancel.v1` | `notif` | command | cancel a news broadcast | `news` | `notif` | `planned` |
| `wa.auth.facts` (+ `.dlq`) | `wa` | event consumer | registration, login and user-membership facts and the snapshot markers for WA analytics; bound to `auth.events` with the exact `message_type` keys listed in the WA contract, never a wildcard | `auth` outbox relay | WA Vector `amqp` source | `conforming` (`wa: wa-api/internal/infrastructure/brokertopology/model.go`, `wa: vector/wa-projection.yaml`); a quorum queue with delivery limit 20, declared and bound by the WA topology command before the producer publishes |
| `wa.content.facts` (+ `.dlq`) | `wa` | event consumer | catalog, goal, goal-achievement and completion facts and the snapshot markers (Content publishes no rating or favorite fact) for WA analytics; bound to `content.events` with the exact `message_type` keys listed in the WA contract, never a wildcard | `content` outbox relay | WA Vector `amqp` source | `conforming` (`wa: wa-api/internal/infrastructure/brokertopology/model.go`, `wa: vector/wa-projection.yaml`); a quorum queue with delivery limit 20, declared and bound by the WA topology command before the producer publishes |
| `wa.comment.facts` (+ `.dlq`) | `wa` | event consumer | comment, question, note and reaction facts and the snapshot markers for WA analytics; bound to `comment.events` with the exact `message_type` keys listed in the WA contract, never a wildcard | `comment` outbox relay | WA Vector `amqp` source | `conforming` (`wa: wa-api/internal/infrastructure/brokertopology/model.go`, `wa: vector/wa-projection.yaml`); a quorum queue with delivery limit 20, declared and bound by the WA topology command before the producer publishes |
| `wa.entitlement.facts` (+ `.dlq`) | `wa` | event consumer | grant revision facts reflected to WA and the snapshot markers for WA analytics; bound to `entitlement.events` with the exact `message_type` keys listed in the WA contract, never a wildcard | `entitlement-api` relay role | WA Vector `amqp` source | `conforming` (`wa: wa-api/internal/infrastructure/brokertopology/model.go`, `wa: vector/wa-projection.yaml`); a quorum queue with delivery limit 20, declared and bound by the WA topology command before the producer publishes |

First boot of the WA store: each producer replays a full snapshot of its facts through its own exchange,
started by the operator or the deploy step with that producer's own command, one producer at a time in the
order `auth`, `content`, `comment`, `entitlement-api`. WA never calls a producer. A run is rerunnable,
because WA deduplicates on `payload.fact_id`. `wa: docs/contracts/wa/analytics-v1/projection-facts.md` owns the
fact shape and the completion check.

Not rows, verified 2026-10-10:
- `authz-sidecar` uses no broker: a synchronous HTTP checker with no AMQP module (`authz-sidecar: go.mod:5-22`, `internal/httpserver/server.go:51-55`).
- `authz-openfga` uses no broker: the engine is PostgreSQL-only (`authz-openfga: docker-compose.yml:27`). The queues its `verification/extraction-handoff/broker/` harness polls are non-runtime test fixtures.
- `entitlement-api` no longer runs a broker identity probe: the projection-worker and its forged-`user_id` probe were retired with the receipt transport (one broker user per service, D-AP-13); no probe queue or routing key exists.

## Legacy queue naming exceptions

Owner decision, 2026-12-13. Retain the exact existing queue names below. A rename alone does
not justify disruption to delayed jobs, failed-job replay, or existing workers. The canonical
grammar still applies to every new name. Each exception ends when its follow-up retires the
existing route after the applicable compatibility window and accounts for ready, unacknowledged,
delayed, and failed jobs.

| Service | Existing work queue | Existing failure queue | Registry target | Beads |
|---|---|---|---|---|
| Content | `content-events` | `content-events.failed` | `content.jobs.outbox` + `content.jobs.outbox.dlq` | `alaa-644qx` |
| Content | `controlled-ops` | `controlled-ops.failed` | `content.jobs.controlled_ops` + `content.jobs.controlled_ops.dlq` | `alaa-1hj0t` |
| Content | `progress` | `progress.failed` | `content.jobs.progress` + `content.jobs.progress.dlq` | `alaa-y46y5` |
| Content | `ratings` | `ratings.failed` | `content.jobs.ratings` + `content.jobs.ratings.dlq` | `alaa-441tv` |
| Comment | `comment-events` | `comment-events.failed` | `comment.jobs.outbox` + `comment.jobs.outbox.dlq` | `alaa-ronb7` |
| Auth | `sms` | `sms.dlq` | Pending owner decision | `alaa-vzkuf` |

Treat this table as registry entries for the exact existing names and owners. These exceptions
cover naming only. Verify vhost ownership, bindings, effective dead-letter routing, and worker
coverage under their usual requirements. Resolve a C3 finding against this table only when source evidence
identifies an existing queue, its owning service, and the exact listed name. Record the checker's raw
exit separately. Findings on other names and unresolved
topology findings still require evidence. The `/alaa-async-messaging` consumer-bounds checker
applies this table to the exact owner and the listed work and failure pair. The deferred fleet migration is `alaa-0oud7`.

## Auth System Campaign ingress

The two exchanges (`auth.system_campaign.commands` and the dead-letter exchange `auth.commands.dlx`) and the
two queues registered above live on the operator-selected vhost (`RABBITMQ_VHOST`, local default `/`)
described in [Vhost placement](#vhost-placement). Deploy places News and Auth on the same vhost, because
News publishes through its normal connection. The ingress has no vhost of its own and no credentials of its
own. Keep both exchanges non-internal and all four objects non-auto-delete. For the payload and
admission scope, follow the [Auth notification contract](27-notification-service-contract.md#system-campaigns).

News publishes as its normal principal `news`. Auth consumes as its normal principal `auth_app`. Deploy
owns the user table and adds exactly these anchored publish and consume grants to the existing ones. Anchor every regex,
because an unanchored pattern also matches longer names:

| Principal | Addition to the write regex | Addition to the read regex |
|---|---|---|
| `news` | `^auth\.system_campaign\.commands$` | none |
| `auth_app` | none | `^auth\.command\.system_campaign\.register\.v1$` |

Auth owns declaration and verification of the exchanges, queues, bindings and policies through its normal
topology jobs, on the normal vhost. The principal that runs those jobs needs configure and read on the new
exchange and write on the campaign queue; verify its grants in Deploy's user table before the first run and
add any that are missing.

`auth.system_campaign.commands` has exactly one binding: the campaign queue, routing key
`system_campaign.register.v1`. It is separate from `auth.commands` because a RabbitMQ write grant covers
the whole exchange. Auth's SMS job lanes on `auth.commands` route by queue name, and their workers
unserialize the message payload, so News gets no write on `auth.commands`. Before activation, verify the single binding and
that `news`'s complete effective write regex does not match `auth.commands`. An unbound key returns `NO_ROUTE`.

News publishes with `mandatory` and requires a positive broker confirm and no return. News sets the
AMQP `user_id` to its broker login, `news` by default. Auth admits a campaign only when the
broker-validated `user_id` equals News's configured login and the exchange and routing key match the
registered values. Auth checks this before application admission.

Apply the `auth-system-campaign-ingress` policy to the live queue with `delivery-limit` 2,
`overflow` `reject-publish`, and `dead-letter-exchange` and `dead-letter-routing-key` set to the
registered DLX and its binding key above. Apply the
`auth-system-campaign-ingress-dlq` policy to the DLQ with `max-length` 100000. Anchor each policy pattern to the full queue name, `^auth\.command\.system_campaign\.register\.v1$` and
`^auth\.command\.system_campaign\.register\.v1\.dlq$`, because an unanchored name also matches the DLQ and
only one policy applies to a queue. Both policies
apply to `quorum_queues` and have priority 0. The publisher stays a manual operator job.

See the [shared status and earlier isolated proof](95-fleet-conformance.md#auth-system-campaign-ingress-evidence).

## The `auth` to `notification` command path

`auth` has no command path to `notification` at all. Since the Magfa cutover (read 2026-10-20) it sends
OTP, security notices and admin campaigns itself: a PostgreSQL ledger and outbox, its own lanes on
`auth.commands`, and lane workers that call Magfa directly (`app/Services/Messaging/Sms/`; canonical design
`docs/notification-latest-plan.md` in `auth`). Mediana is inactive. That is not a path to `notification`; it
is recorded here so the next agent does not conclude from `auth`'s code that a direct provider call is the
platform pattern. `33-outbound-messaging-provider-contract.md` owns how such a provider call behaves.

The name the path will take when it is built: `auth` publishes to exchange `notification.commands` with
routing key `sms.send_pattern.v1`, landing in the existing `notification.command.sms.send_pattern.v1`
queue. `auth` declares nothing. No new name is registered, because the receiver's queue already exists —
which is the point of the command topology.

Until that change ships, `auth` is the fleet's one service that reaches an external provider on the
user-facing login path with no broker between them, so a Mediana outage is an `auth` outage.

## `notification` and `notif`

The `notification` repository is retired and `notif` remains paused. Their queue entries and the migration
plan below are historical. Route new delivery work to `auth` per `27-notification-service-contract.md`.

- `notif` is not live. Its repository is a scaffold: its own `docs/BIG_PICTURE.md` marks domain behaviour,
  storage, queues, and route families as unconfirmed until implemented, and no Go file declares a queue.
  Every `notif` row above is `planned` and is evidence of a committed design, not of a running consumer.
- The migration is family-by-family, not service-by-service: `notif` binds its own queues to the existing
  `notification.commands` exchange and shadow-processes one family at a time, comparing receipts against
  `notification` before each cutover. Producers change nothing throughout — same exchange, same routing
  keys, same envelopes — which is the property the command topology was chosen for.
- `notification.command.notification.store.v1` does not migrate. It stays on `notification`, frozen except
  for security fixes, until the in-app inbox finds its own service.
- Do not delete a `notification` row from this table when its `notif` counterpart starts consuming. Both
  rows stay until the cutover completes for that family, because during the shadow window both queues exist.

## Companion skills

- `/alaa-async-messaging` — prefetch, acknowledgement, publisher
  confirms, quorum-queue policy, and DLQ replay for any queue in this table.
- `/alaa-laravel-job-rabbitmq` or `/alaa-laravel-rabbitmq-ext-amqp`, by the driver package a service
  requires — Laravel producer and consumer wiring for the Laravel services above.
- `/alaa-golang` — Go producer message structs and their snake_case tags.
- `/alaa-prompting-guide` — every model and effort question.
