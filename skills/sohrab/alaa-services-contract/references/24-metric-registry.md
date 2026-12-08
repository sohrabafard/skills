# Metric Registry

This file owns every Ala application metric **name**, the grammar those names follow, and the rule that a
metric is registered here before it is emitted. It is the complete list: a service building a dashboard,
an alert, or a new metric reads this file and nothing else to learn what the fleet already calls things.

What this file does not own:
- **Whether a signal is required**, which alert or SLO gate it feeds, the label allow and deny lists beyond
  the request-middleware boundary, the cardinality budget, histogram bucket policy, and exemplar
  requirement level — `/alaa-observability-soc` owns all of it, and it
  wins whenever the two appear to disagree about whether something is required.
- The **`/metrics` endpoint, scraping, and Collector placement** — `21-alaa-platform-observability-directive.md`.
- The **request-middleware label boundary** — `20-operational-and-observability-contract.md`.
- **Log field names, `OTEL_*` variables, and trace naming** — `21-alaa-platform-observability-directive.md`.

## Naming grammar

Every application metric name matches `^alaa_[a-z0-9]+(_[a-z0-9]+)*$` and carries the suffix its type
requires:

| Type | Suffix | Example |
|---|---|---|
| Counter | `_total` | `alaa_http_requests_total` |
| Duration histogram | `_seconds` | `alaa_http_request_duration_seconds` |
| Size | `_bytes` | `alaa_worker_memory_bytes` |
| Gauge | none | `alaa_http_requests_in_flight` |

Rules, each with the failure it prevents:
- The `alaa_` prefix is unconditional for every metric a service's own code registers. A dashboard or alert
  written against `alaa_http_requests_total` breaks silently for the one service that called it
  `http_requests_total`, and the breakage looks like an outage in the panel rather than a naming defect.
- Base units only: seconds, not milliseconds; bytes, not kilobytes. Two services reporting the same quantity
  in different units cannot share one alert threshold, and the mismatch is invisible in the metric name.
- A metric that a shared kit or base library registers is prefixed **at the kit**, and its consumers
  re-generate. Fixing it per service leaves the next service built on that kit non-conforming on its first
  day, so the defect reproduces faster than it is repaired.
- Metrics emitted by an infrastructure component the fleet did not write — HAProxy's own Prometheus
  endpoint, RabbitMQ's, OpenFGA's, Postgres exporters, Vector's `internal_metrics` — keep their upstream
  names and are out of scope for the prefix rule. Renaming them breaks the upstream dashboards that ship
  with them. Only names a repository's own code chooses are governed here.

## Registering a metric before emitting it

A service may define a metric the registry does not have. It adds the row **before** the code that emits it
merges. Adding a row is a normal change and needs no approval; emitting an unregistered name is a contract
violation on the day it merges.

1. Add the row to the correct table below with every column filled.
2. Reuse an existing family name whenever the new metric measures the same thing. A second spelling of one
   measurement is worse than no metric, because two panels then disagree and an operator must learn which
   service uses which.
3. Renaming or removing a registered name follows the deprecation procedure in
   `22-failure-load-and-deprecation-contract.md`; a metric name is a contract surface there.

Why the registry exists rather than a per-service catalogue: an agent building a new service reads this file
and emits at least what its neighbours emit, and an agent adding something new makes every other service
aware of it in the same change. A per-service catalogue gives neither property.

Observable that decides compliance: every metric-name constant in a repository appears as a row below, and
every row marked `platform-wide` appears in the repository's metric-name constants for any service that has
the behaviour the row measures.

## Baseline: what every long-lived Ala service emits

These seven are the floor. A service serving HTTP traffic emits all of them, with no per-service exception.

| Metric | Type | Labels | Owner | Measures |
|---|---|---|---|---|
| `alaa_http_requests_total` | counter | `http_route`, `method`, `status_class`, `service`, `env` | platform-wide | every HTTP request the service serves |
| `alaa_http_request_duration_seconds` | histogram | `http_route`, `method`, `status_class`, `service`, `env` | platform-wide | end-to-end request duration |
| `alaa_http_request_failures_total` | counter | `http_route`, `method`, `status_class`, `service`, `env` | platform-wide | requests that failed |
| `alaa_http_requests_in_flight` | gauge | `http_route`, `method` | platform-wide | concurrent in-flight requests; the observable behind the ingress admission limit in `22-failure-load-and-deprecation-contract.md` |
| `alaa_service_ready` | gauge | `service`, `env` | platform-wide | `1` when `/api/ready` answers ready, `0` when not |
| `alaa_service_readiness_failures_total` | counter | `service`, `env`, `check`, `required` | platform-wide | readiness check failures; `required` is `true` or `false`, so a page can ignore optional checks |
| `alaa_requests_deadline_exhausted_total` | counter | `http_route`, `service`, `env` | platform-wide | requests refused without calling anything because the inherited deadline had no remaining budget; the observable behind the request deadline in `22-failure-load-and-deprecation-contract.md` |

## Conditional families: emitted when the service has the behaviour

A service that has the behaviour uses these exact names. A service that does not have the behaviour emits
nothing rather than inventing a near-miss name.

### Authorization and validation
| Metric | Type | Owner | Measures |
|---|---|---|---|
| `alaa_auth_context_invalid_total` | counter | platform-wide | trusted-context parse or validation failures at ingress |
| `alaa_authz_denied_total` | counter | platform-wide | authorization denials |
| `alaa_input_validation_failed_total` | counter | platform-wide | request validation failures |
| `alaa_rate_limit_exceeded_total` | counter | platform-wide | requests rejected by a rate limit |

### Pagination
| Metric | Type | Labels | Owner | Measures |
|---|---|---|---|---|
| `alaa_pagination_client_failures_total` | counter | `http_route`, `purpose`, `code` | any service with keyset pagination | client-recoverable pagination failures by bounded route, code-owned purpose, and stable error code |
| `alaa_pagination_server_failures_total` | counter | `http_route`, `purpose`, `category` | any service with keyset pagination | pagination server failures by bounded route, code-owned purpose, and bounded failure category |
| `alaa_pagination_reply_hydration_nodes` | gauge | `purpose`, `truncated` | any service with bounded reply hydration | reply nodes materialized for a keyset page, split only by code-owned purpose and bounded truncation state |
| `alaa_pagination_requests_total` | counter | `http_route`, `purpose`, `mode` | any service running dual-mode pagination during a keyset migration | successfully served list responses split by the pagination mode actually used, so a legacy-selector removal gate has a server-side observable instead of a point-in-time client survey. `mode` is bounded to `legacy` and `keyset` |

### Database
| Metric | Type | Owner | Measures |
|---|---|---|---|
| `alaa_db_queries_total` | counter | any service with a database | executed queries |
| `alaa_db_query_duration_seconds` | histogram | any service with a database | query duration |
| `alaa_db_query_failures_total` | counter | any service with a database | failed queries |
| `alaa_db_connections_active` | gauge | any service with a database | active connections |
| `alaa_db_pool_in_use` | gauge | any service with a database | the observable behind the pool bound in `22-failure-load-and-deprecation-contract.md` |
| `alaa_db_pool_idle` | gauge | any service with a database | idle pooled connections |
| `alaa_db_pool_wait_seconds` | histogram | any service with a database | time spent waiting to acquire a pooled connection |
| `alaa_db_session_guard_seconds` | gauge | any Go service built on `alaa-go-chi` with a database | the effective server-side session guard in seconds, as the server reports it on the connection sampled; `0` is PostgreSQL's own encoding for disabled |
| `alaa_db_session_guard_observed` | gauge | same | `1` when the guard was read successfully, `0` when the read failed, so a disabled guard is distinguishable from an unread one |

Where the driver and database support them safely: `alaa_db_transactions_total`,
`alaa_db_transaction_duration_seconds`, `alaa_db_lock_wait_seconds`, `alaa_db_deadlocks_total`.

### The two `alaa_db_session_guard_*` families: their labels, and why there are two

Registered 2026-08-11 on the registry owner's approval, ahead of emission, for
`alaa-go-chi`'s `docs/change-requests/2026-08-11-pgkit-session-guard-runtime-verification.md`. They
exist because that kit's ratified pooled/direct boundary hands `statement_timeout`, `lock_timeout` and
`idle_in_transaction_session_timeout` to the pooler and the database on a pooled lane, leaving no way
to answer "is this service actually guarded" without a manual session.

- **Labels: `guard`, `lane`.** `guard` is closed to `statement_timeout`, `lock_timeout`,
  `idle_in_transaction_session_timeout`; `lane` is closed to `runtime`, `admin`. Both are
  compile-time constants in the kit, so nothing in a request, tenant, host, or connection can extend
  either set. Add no per-connection, per-host, per-database or per-tenant label: the question these
  answer is per-service, and the connection-level detail belongs in a log reached through `trace_id`.
- **Worst-case series: 3 `guard` x 2 `lane` = 6 per family, 12 across both, per service per
  environment**, with `service` and `env` arriving as const labels. Invariant under attack traffic
  because no request path reaches either label.
- **Two families, not one, and this is not a second spelling of one measurement.** The value alone
  cannot distinguish *disabled on purpose* from *never configured* from *the read failed*, because `0`
  is PostgreSQL's own encoding for disabled. With the companion, the first two are `observed=1,
  value=0` and the third is `observed=0`, and series absence means only that the service is not
  reporting.
- **A gauge carrying `_seconds` is deliberate**, matching `alaa_queue_consumer_lag_seconds` and
  `alaa_outbox_oldest_age_seconds`: the base-unit rule governs, and the type-suffix table's "gauge:
  none" applies to gauges that measure no unit.
- **`{guard="statement_timeout", lane="admin"}` is `0` on a correctly configured service**, because
  that kit's `PG_MIGRATE_STATEMENT_TIMEOUT` defaults to `0` by ratified design. Measured against a real
  stack on 2026-08-11. An alert that does not exclude it fires on correct configuration from its first
  day. Alert authorship and severity remain `$alaa-observability-soc`'s.

### Downstream dependency
| Metric | Type | Owner | Measures |
|---|---|---|---|
| `alaa_dependency_requests_total` | counter | any service with an outbound call | outbound dependency calls |
| `alaa_dependency_request_duration_seconds` | histogram | any service with an outbound call | dependency call duration |
| `alaa_dependency_request_failures_total` | counter | any service with an outbound call | failed dependency calls |
| `alaa_dependency_timeouts_total` | counter | any service with an outbound call | per-attempt timeouts as defined in `22-failure-load-and-deprecation-contract.md` |
| `alaa_dependency_checks_total` | counter | `content` today; adoptable | readiness dependency probes executed |
| `alaa_dependency_check_duration_seconds` | histogram | `content` today; adoptable | readiness dependency probe duration |

### Queue and async
| Metric | Type | Owner | Measures |
|---|---|---|---|
| `alaa_queue_messages_published_total` | counter | any publisher | messages published to the broker |
| `alaa_queue_messages_consumed_total` | counter | any consumer | messages consumed |
| `alaa_queue_message_failures_total` | counter | any consumer | handler failures |
| `alaa_queue_message_duration_seconds` | histogram | any consumer | handler duration |
| `alaa_queue_retries_total` | counter | any consumer | redeliveries and retries |
| `alaa_queue_dead_letter_total` | counter | any consumer | messages dead-lettered |
| `alaa_queue_backlog` | gauge | any consumer with backlog visibility | messages awaiting consumption; the observable behind the queued path in `22-failure-load-and-deprecation-contract.md` |
| `alaa_queue_consumer_lag_seconds` | gauge | any consumer with backlog visibility | age of the oldest unconsumed message |

### Outbox
One family, because three spellings exist today and no panel can read all three.

| Metric | Type | Owner | Measures |
|---|---|---|---|
| `alaa_outbox_depth` | gauge | any service with an outbox | rows awaiting publish |
| `alaa_outbox_oldest_age_seconds` | gauge | any service with an outbox | age of the oldest unpublished row |
| `alaa_outbox_published_total` | counter | any service with an outbox | rows successfully published |
| `alaa_outbox_publish_failures_total` | counter | any service with an outbox | publish attempts that failed |
| `alaa_outbox_quarantined_total` | counter | any Go service built on `alaa-go-chi` with a bounded outbox lane | rows that reached the terminal `quarantined` state, at the attempt limit or as undecodable at claim time; the only signal that moves up on a delivery loss, because quarantine lowers `alaa_outbox_depth` and `alaa_outbox_oldest_age_seconds` |

### Worker and runtime
| Metric | Type | Owner | Measures |
|---|---|---|---|
| `alaa_worker_jobs_in_progress` | gauge | any service with workers | jobs currently executing |
| `alaa_worker_restarts_total` | counter | any service with workers | worker restarts |
| `alaa_worker_memory_bytes` | gauge | any service with workers | worker resident memory |
| `alaa_service_restarts_total` | counter | any service that can observe it | process restarts, when available from the app boundary or local runtime tracking |
| `alaa_job_lane_depth` | gauge | any service with a lane-partitioned job queue | jobs waiting per lane |
| `alaa_job_lane_oldest_age_seconds` | gauge | same | age of the oldest waiting job per lane |
| `alaa_job_dead_depth` | gauge | same | jobs in the terminal dead state |
| `alaa_seed_runs_total` | counter | any service with a seed runner | seed executions by outcome |
| `alaa_http_server_error_total` | counter | any Go service built on `alaa-go-chi` | server-level faults bridged from the HTTP server's own error log: TLS handshake failures, header-read timeouts, malformed `Content-Length` |

Go services also expose goroutine count, GC cycles, GC pause duration, and heap usage through the official
Prometheus Go collectors rather than hand-rolled gauges; those keep their upstream names. Laravel and Octane
services also expose Octane worker count, worker restart count, queue worker failure count, queue busy
signals, and long job execution time under the `alaa_worker_*` names above.

### Kit-emitted families (owned by the consuming service)

A Go service built on `alaa-go-chi` publishes these under its own name, so the service that emits them owns
them. Each family is emitted only by a service that uses the matching package; a service without that
behaviour emits nothing under the name. `service` and `env` arrive as const labels. Every variable label
below is a closed set chosen in code, never a request, tenant, user or operation identifier.

| Metric | Type | Labels | Owner | Measures |
|---|---|---|---|---|
| `alaa_job_runner_state` | gauge | `lane`, `state` | any service with a job runner | `1` for the state a lane is in and `0` for every other state in the closed set |
| `alaa_job_runner_transitions_total` | counter | `lane` | same | job-runner state changes per lane; shows a flap a gauge misses between two scrapes |
| `alaa_mq_session_phase` | gauge | `role`, `phase` | any service with a broker session | `1` for the phase a broker role is in and `0` for every other phase in the closed set |
| `alaa_mq_session_transitions_total` | counter | `role` | same | broker-session phase changes per role; shows a flap a gauge misses between two scrapes |
| `alaa_ctlops_operations_total` | counter | `operation_key`, `risk` | any service with ControlledOps | operations created |
| `alaa_ctlops_transitions_total` | counter | `operation_key`, `from`, `to` | same | lifecycle status transitions |
| `alaa_ctlops_admission_decisions_total` | counter | `operation_key`, `kind`, `decision` | same | execution admission decisions |
| `alaa_ctlops_approvals_total` | counter | `operation_key`, `decision` | same | approval decisions |
| `alaa_ctlops_hash_mismatches_total` | counter | `operation_key`, `stage` | same | canonical hash mismatches detected at approval or admission |
| `alaa_ctlops_attempt_duration_seconds` | histogram | `operation_key`, `kind` | same | attempt duration |
| `alaa_bulk_operations_total` | counter | `operation_key`, `status` | any service with bulk operations | attempts finalized, by terminal status |
| `alaa_bulk_items_total` | counter | `operation_key`, `outcome` | same | items finalized, by item outcome |
| `alaa_bulk_chunk_duration_seconds` | histogram | `operation_key`, `stage` | same | duration of one transaction-granularity commit unit |
| `alaa_bulk_claim_contention_total` | counter | `operation_key` | same | execution triggers that could not claim because the work was already over |
| `alaa_bulk_execution_waits_total` | counter | `operation_key` | same | execution triggers that waited because a live owner held the execution lease; expected behaviour, so never alert on it as contention |
| `alaa_bulk_cancelled_total` | counter | `operation_key` | same | attempts stopped at a cooperative cancellation boundary |
| `alaa_bulk_resumes_total` | counter | `operation_key` | same | attempts resumed after durable lease expiry |
| `alaa_bulk_execution_lease_lost_total` | counter | `operation_key` | same | executions stopped after losing the durable execution lease |
| `alaa_bulk_execution_lease_release_failures_total` | counter | `operation_key` | same | non-terminal exits whose lease release failed, leaving the lease live until expiry |
| `alaa_redis_cache_reads_total` | counter | `result` | any service with a Redis cache | cache read outcomes |
| `alaa_redis_operations_total` | counter | `operation`, `result` | any service with Redis | Redis transport operations |
| `alaa_redis_operation_duration_seconds` | histogram | `operation`, `result` | same | Redis transport operation duration |
| `alaa_redis_pool_hits_total` | counter | none | same | pool connection hits |
| `alaa_redis_pool_misses_total` | counter | none | same | pool connection misses |
| `alaa_redis_pool_timeouts_total` | counter | none | same | pool wait timeouts |
| `alaa_redis_pool_waits_total` | counter | none | same | pool waits |
| `alaa_redis_pool_wait_duration_seconds_total` | counter | none | same | cumulative pool wait time in seconds |
| `alaa_redis_pool_unusable_total` | counter | none | same | unusable pool connection observations |
| `alaa_redis_pool_stale_connections_total` | counter | none | same | stale connections removed |
| `alaa_redis_pool_connections` | gauge | `state` | same | pool connections and pending requests by state |
| `alaa_ch_queries_total` | counter | `operation`, `result` | any service with a ClickHouse read lane | read-lane transport calls |
| `alaa_ch_query_duration_seconds` | histogram | `operation`, `result` | same | read-lane call duration, from dispatch through stream consumption |
| `alaa_ch_pool_connections` | gauge | `state` (`open`, `idle`, `max_open`, `max_idle`) | same | connection pool state and configured bounds |
| `alaa_filter_decisions_total` | counter | `set`, `outcome` | any service that decodes filters | filter decode decisions per set and outcome |

## Service-owned business families

Each row belongs to the service that owns the behaviour. Adding a business family adds it here in the same
change; a per-feature metric tree that is not listed here is not part of the contract and will not appear on
platform dashboards.

| Metric | Type | Owner | Measures | Evidence |
|---|---|---|---|---|
| `alaa_auth_login_attempts_total` | counter | `auth` | login attempts | `app/Support/Observability/MetricsRegistry.php` |
| `alaa_auth_login_failures_total` | counter | `auth` | failed logins | `MetricsRegistry.php` |
| `alaa_auth_token_issued_total` | counter | `auth` | access tokens issued | `MetricsRegistry.php` |
| `alaa_auth_token_refreshed_total` | counter | `auth` | successful refreshes | `MetricsRegistry.php` |
| `alaa_auth_token_refresh_failures_total` | counter | `auth` | failed refreshes | `MetricsRegistry.php` |
| `alaa_auth_totp_step_up_total` | counter | `auth` | TOTP step-up challenges completed | `MetricsRegistry.php` |
| `alaa_auth_totp_step_up_failures_total` | counter | `auth` | failed TOTP step-ups | `MetricsRegistry.php` |
| `alaa_auth_messaging_campaign_deliveries_total` | counter | `auth` | campaign delivery rows reaching a final status, by `channel` (`sms`, `bale`) and `outcome` (`accepted`, `failed`, `skipped`, `cancelled`, `unknown`) | `app/Support/Observability/MetricsRegistry.php` |
| `alaa_auth_otp_sms_issued_total` | counter | `auth` | OTP SMS messages issued, by `purpose` and `project` | `app/Services/Auth/AuthService.php`, listed in `MetricsRegistry.php` |
| `alaa_gateway_totp_proof_verifications_total` | counter | `gateway` | TOTP step-up proof verifications, by outcome | emitted by the gateway's Vector pipeline; labels and production path below |
| `alaa_content_requests_total` | counter | `content` | content requests served | emitted in `content` |
| `alaa_content_access_denied_total` | counter | `content` | content access denials | emitted in `content` |
| `alaa_content_filter_executions_total` | counter | `content` | filter-pipeline executions | emitted in `content` |
| `alaa_outbox_failed_depth` | gauge | `content` | outbox rows in the failed state | `content: app/Support/Observability/MetricNames.php` |
| `alaa_video_playback_authorizations_total` | counter | `content`, `vod` | playback authorization decisions | emitted in `content` |
| `alaa_controlled_operations_total` | counter | `content`, via the shared controlled-ops package | controlled operations started | emitted in `content` |
| `alaa_controlled_operation` | gauge | same | controlled operations currently running | emitted in `content` |
| `alaa_controlled_operation_duration_seconds` | histogram | same | controlled-operation duration | emitted in `content` |
| `alaa_controlled_operation_items_total` | counter | same | items processed | emitted in `content` |
| `alaa_controlled_operation_progress_updates_total` | counter | same | progress updates emitted | emitted in `content` |
| `alaa_controlled_operation_retries_total` | counter | same | controlled-operation retries | emitted in `content` |
| `alaa_controlled_operation_totp_bypass_total` | counter | same | TOTP bypasses taken on a controlled operation | emitted in `content` |
| `alaa_comment_created_total` | counter | `comment` | comments created | `app/Support/Observability/MetricCatalog.php:239` |
| `alaa_comment_deleted_total` | counter | `comment` | comments deleted | `MetricCatalog.php:244` |
| `alaa_comment_moderation_actions_total` | counter | `comment` | moderation actions | `MetricCatalog.php:249` |
| `alaa_ticket_created_total` | counter | `ticket` | tickets created | contract-declared |
| `alaa_ticket_reply_created_total` | counter | `ticket` | ticket replies created | contract-declared |
| `alaa_ticket_status_changed_total` | counter | `ticket` | ticket status transitions | contract-declared |
| `alaa_wa_ingest_batches_received_total`, `alaa_wa_ingest_batches_rejected_total`, `alaa_wa_ingest_events_total`, `alaa_wa_ingest_events_rejected_total`, `alaa_wa_ingest_events_unmatched_total`, `alaa_wa_ingest_event_type_unknown_total`, `alaa_wa_ingest_business_event_invalid_total`, `alaa_wa_ingest_identifier_format_invalid_total`, `alaa_wa_ingest_segment_span_invalid_total` | counter | `wa` (Vector ingest) | batches and events received, rejected, unmatched or flagged at ingest; no labels | `wa: vector/wa-vector.yaml`, `docs/observability/wa-metrics-catalog/20-ingest-series.md` |
| `alaa_wa_sink_events_written_total`, `alaa_wa_sink_write_errors_total`, `alaa_wa_sink_buffer_discarded_events_total`, `alaa_wa_sink_request_discarded_events_total`, `alaa_wa_sink_terminal_failure_notifications_total` | counter | `wa` (Vector ingest) | ClickHouse sink writes, write errors, discards and terminal failures, by `table` | `wa: docs/observability/wa-metrics-catalog/30-sink-series.md` |
| `alaa_wa_sink_buffer_events`, `alaa_wa_sink_buffer_bytes` | gauge | `wa` (Vector ingest) | sink buffer occupancy, by `table` | same |
| `alaa_wa_sink_write_duration_seconds` | histogram | `wa` (Vector ingest) | ClickHouse sink write duration, by `table` | same |
| `alaa_wa_projection_deliveries_received_total`, `alaa_wa_projection_facts_accepted_total`, `alaa_wa_projection_fields_dropped_total` | counter | `wa` (projection intake) | producer deliveries read, facts accepted and payload fields stripped, by `source` (`auth`, `content`, `comment`, `entitlement`) | `wa: vector/wa-projection.yaml`, `docs/observability/wa-metrics-catalog/80-projection-intake-series.md` |
| `alaa_wa_projection_facts_rejected_total` | counter | `wa` (projection intake) | deliveries rejected and acknowledged, by `source` and `reason` (`envelope`, `trust`, `unknown_type`, `payload`, `identifier`, `future_time`) | same |
| `alaa_wa_projection_fact_lag_seconds` | histogram | `wa` (projection intake) | receipt time minus `occurred_at` of live facts, by `source` | same |
| `alaa_wa_projection_sink_events_written_total`, `alaa_wa_projection_sink_write_errors_total`, `alaa_wa_projection_sink_discarded_events_total` | counter | `wa` (projection intake) | projection sink writes, errors and discards, by `table` | same |
| `alaa_wa_projection_sink_buffer_events` | gauge | `wa` (projection intake) | projection sink buffer occupancy, by `table` | same |
| `alaa_wa_report_winner_mismatches` | gauge | `wa` (operator probe) | raw report winners that differ from the stored ones; no labels | `wa: scripts/check_report_winners.sh` |
| `alaa_reports_memo_reads_total` | counter | `wa` (`wa-api`) | report lookups of the in-process generation memo, by `result` (`hit`, `miss`) | `wa: wa-api/internal/observability/serving.go` |
| `alaa_reports_warm_dropped_total` | counter | `wa` (`wa-api`) | warm-set reads dropped because a cycle could not start them within one generation | same |
| `alaa_reports_cache_reads_total` | counter | `wa` (`wa-api`) | report answer cache lookups, by `route` and `result` (`hit`, `miss`, `bypass`); the per-route split of the kit's Redis cache read counter | same |
| `alaa_reports_cache_unstored_total` | counter | `wa` (`wa-api`) | answers computed after a miss and not stored, by `reason` (`degraded`, `unsettled`, `oversize`) | same |
| `alaa_reports_snapshot_reads_total` | counter | `wa` (`wa-api`) | report reads after selecting a snapshot generation, by `result` (`hit`, `fallback`) | same |
| `alaa_entitlement_grant_mutations_total` | counter | `entitlement-api` (api, HTTP and gRPC) | grant create, update, revoke | owed rename of `entitlement_grant_mutations_total` (`metrics.go:123`) |
| `alaa_entitlement_access_queries_total` | counter | `entitlement-api` (api) | access queries served | owed rename of `entitlement_access_queries_total` (`metrics.go:130`) |
| `alaa_entitlement_expansion_duration_seconds` | histogram | `entitlement-api` (expansion-worker; not exposed) | audience-expansion duration | owed rename of `entitlement_expansion_duration_seconds` (`metrics.go:181`) |
| `alaa_entitlement_worker_batches_total` | counter | `entitlement-api` (expansion-worker; not exposed) | worker batches claimed | owed rename of `entitlement_worker_batches_total` (`metrics.go:189`); its `worker` label is the pod hostname, not a closed set |
| `alaa_entitlement_worker_attempts_total` | counter | `entitlement-api` (expansion-worker; not exposed) | worker attempts | owed rename of `entitlement_worker_attempts_total` (`metrics.go:196`) |
| `alaa_entitlement_projection_relay_publications_total` | counter | `entitlement-api` (projection-worker) | task relay publication attempts, by outcome | `internal/observability/projection_metrics.go:108` |
| `alaa_entitlement_projection_relay_resubmissions_total` | counter | `entitlement-api` (projection-worker) | tasks claimed again after a lease expiry or an outcome timeout, by `reason` (`outcome_timeout`, `lease_expired`); still live | `internal/observability/projection_metrics.go:112` |
| `alaa_entitlement_projection_bulk_pauses_total` | counter | `entitlement-api` (projection-worker) | bulk parts held back at the unresolved-task bound | `internal/observability/projection_metrics.go:116` |
| `alaa_entitlement_projection_tasks_unresolved` | gauge | `entitlement-api` (projection-worker) | issued projection tasks without a recorded outcome, by phase | `internal/observability/projection_metrics.go:120` |
| `alaa_entitlement_projection_oldest_unresolved_seconds` | gauge | `entitlement-api` (projection-worker) | age of the oldest unresolved projection task, by phase | `internal/observability/projection_metrics.go:124` |
| `alaa_entitlement_projection_relay_pass_failures_total` | counter | `entitlement-api` (projection-worker) | failed relay pass steps, by stage | `internal/observability/projection_metrics.go:128` |
| `alaa_entitlement_projection_blocked_rules` | gauge | `entitlement-api` (projection-worker) | rules blocked until exact-rule repair, by rule kind | `internal/observability/projection_metrics.go:132` |
| `alaa_entitlement_projection_oldest_published_without_outcome_seconds` | gauge | `entitlement-api` (projection-worker) | age of the oldest published task still without a recorded outcome, by phase | `internal/observability/projection_metrics.go:136` |
| `alaa_entitlement_projection_reflector_outcomes_total` | counter | `entitlement-api` (reflector) | outcome rows written by the reflector, by `phase`, `outcome` and `code` | `internal/observability/projection_metrics.go:166` |
| `alaa_entitlement_projection_reflector_dispositions_total` | counter | `entitlement-api` (reflector) | reflector delivery decisions, by `disposition` | `internal/observability/projection_metrics.go:170` |
| `alaa_entitlement_projection_reflector_handler_duration_seconds` | histogram | `entitlement-api` (reflector) | duration of one reflector handler invocation, by `result` (`recorded`, `settled`, `held`, `requeued`) | `internal/observability/projection_metrics.go:174` |
| `alaa_entitlement_projection_reflector_openfga_requests_total` | counter | `entitlement-api` (reflector) | OpenFGA requests of the reflector, by `op` (`write`, `read_exact`, `read_page`) and `class` | `internal/observability/projection_metrics.go:179` |
| `alaa_entitlement_projection_reflector_openfga_duration_seconds` | histogram | `entitlement-api` (reflector) | duration of one reflector OpenFGA request, by `op` | `internal/observability/projection_metrics.go:183` |
| `alaa_entitlement_projection_reflector_paused` | gauge | `entitlement-api` (reflector) | 1 while a reflector consumer is cancelled because its dependencies are not ready | `internal/observability/projection_metrics.go:188` |
| `alaa_entitlement_projection_reflector_held_deliveries` | gauge | `entitlement-api` (reflector) | deliveries the reflector holds unsettled during a dependency outage | `internal/observability/projection_metrics.go:192` |
| `alaa_entitlement_projection_reflector_live_claims` | gauge | `entitlement-api` (reflector) | unexpired per-rule engine claims | `internal/observability/projection_metrics.go:196` |
| `alaa_entitlement_projection_reflector_attempts_exhausted_total` | counter | `entitlement-api` (reflector) | tasks whose attempt counter reached the limit and were recorded `dead_lettered` | `internal/observability/projection_metrics.go:200` |
| `alaa_entitlement_projection_failed_terminal_tasks` | gauge | `entitlement-api` (projection-worker) | tasks whose recorded outcome is a terminal failure, by phase | `internal/observability/projection_metrics.go:140` |
| `alaa_entitlement_projection_gauges_last_refresh_timestamp_seconds` | gauge | `entitlement-api` (projection-worker) | Unix time of the last projection gauge refresh | `internal/observability/projection_metrics.go:144` |
| `alaa_entitlement_projection_relay_pass_duration_seconds` | histogram | `entitlement-api` (projection-worker) | duration of one relay pass, by result | `internal/observability/projection_metrics.go:148` |
| `alaa_entitlement_projection_change_settle_seconds` | histogram | `entitlement-api` (projection-worker) | source commit to checkpoint settlement time | `internal/observability/projection_metrics.go:153` |
| `alaa_entitlement_projection_pending_parts` | gauge | `entitlement-api` (projection-worker) | manifest parts accepted but not yet materialized into tasks | `internal/observability/projection_metrics.go:158` |
| `alaa_entitlement_projection_write_fence_raised_seconds` | gauge | `entitlement-api` (projection-worker) | seconds the source write fence has been raised; 0 while lifted | `internal/observability/projection_metrics.go:162` |
| `alaa_authz_decisions_total` | counter | `authz-sidecar` | allow/deny decisions; label `cache` is a closed set (`hit`, `miss`, `bypass`, `disabled`, `error`, `rejected`), and an unknown value is forced to `bypass` (`authz-sidecar: internal/decision/engine.go:56-77`) | owed rename of `authz_sidecar_decisions_total`; the `cache` label is emitted today |
| `alaa_authz_decision_duration_seconds` | histogram | `authz-sidecar` | decision duration | owed rename of `authz_sidecar_decision_duration_seconds` |
| `alaa_authz_openfga_requests_total` | counter | `authz-sidecar` | outbound OpenFGA calls, by `operation` (check, batch_check, list_objects, read_model, validate_model, healthz) and outcome | owed rename of `authz_sidecar_openfga_requests_total` |
| `alaa_authz_openfga_request_duration_seconds` | histogram | `authz-sidecar` | outbound OpenFGA call duration | owed rename of `authz_sidecar_openfga_request_duration_seconds` |
| `alaa_authz_cache_requests_total` | counter | `authz-sidecar` | normalization-cache hits and misses; the `cache="decision"` series is always `miss` while `AUTHZ_DECISION_CACHE_MODE` is `off`, and is `hit` or `miss` from the shared decision cache in mode `redis` | owed rename of `authz_sidecar_cache_requests_total` (`authz-sidecar: internal/observability/metrics.go:103-109`); mode semantics: `authz-sidecar: docs/integrations/gateway/authz-sidecar-contract.md:561-562` |
| `alaa_authz_cache_clear_total` | counter | `authz-sidecar` | decision-cache clear attempts, by `scope` (`decision`, `subject`, `project`, `none` when refused before the body is parsed; there is no `global` scope) and `outcome` (`cleared`, `partial`, `rate_limited`, `shed`, `unavailable`, `refused_disabled`, `refused_cidr`, `refused_gateway_credential`, `refused_identity`, `refused_permission`, `refused_tenant`, `refused_validation`); never sampled; no identity label | emitted (CACHE-1 P5, `authz-sidecar` `ac89ce0`: `internal/observability/cache_clear.go:15,73-82`, `internal/httpserver/clear.go:298`); the series exists only while the clear route is mounted, which needs `AUTHZ_DECISION_CACHE_MODE=redis` and a non-empty clear CIDR list; RFC 0007 still spells it `authz_sidecar_cache_clear_total` (authz-openfga to fix) |
| `alaa_authz_decision_cache_redis_duration_seconds` | histogram | `authz-sidecar` | decision-cache Redis call round-trip time, by `operation` (`read`, `create_token`, `write_entry`, `rotate_token`, `unlink`, `cooldown`, `cooldown_release`) and `outcome` (`ok`, `error`) | emitted in mode `redis` only (CACHE-1 P4/P5, `authz-sidecar` `ac89ce0`: `internal/decisioncache/metrics.go:12,70-74,100-109`; operations `metrics.go:30-33`, `clear.go:59-61`); no key, token, user, object or project label |
| `alaa_authz_decision_cache_writes_total` | counter | `authz-sidecar` | decision-cache write-backs, by `outcome` (`written`, `failed`, `skipped_rate`, `skipped_expired`, `skipped_queue`, `skipped_breaker`) | emitted in mode `redis` only (`authz-sidecar: internal/decisioncache/metrics.go:13,38-43,75-78,111-115`) |
| `alaa_authz_decision_cache_rejected_total` | counter | `authz-sidecar` | decision-cache entries read but not served, by `reason` (`mac_mismatch`, `token_rotated`, `unknown_version`, `unknown_kid`, `malformed`, `token_absent`, `expired`, `future_dated`) | emitted in mode `redis` only (`authz-sidecar: internal/decisioncache/metrics.go:14,48-55,79-82,117-121`); a clear raises `token_rotated`, not `mac_mismatch` (`internal/decisioncache/cache.go:353-358`) |
| `alaa_authz_decision_cache_breaker_open` | gauge | `authz-sidecar` | 1 while the decision-cache Redis breaker is open and decisions go to the engine, else 0; no labels; a call slower than 80% of the Redis timeout counts as a breaker failure | emitted in mode `redis` only (`authz-sidecar: internal/decisioncache/metrics.go:15,83-86,129-137`) |
| `alaa_authz_decision_cache_armed` | gauge | `authz-sidecar` | 1 while this replica holds a valid redis-mode lease and serves from the decision cache; 0 while disarmed, before the first arm, or in mode `off`; no labels. Alert on 0 in mode `redis`: a replica that never arms (Redis down at start, a wrong ACL) emits no other alertable signal | emitted (`authz-sidecar` `051ef44`: `internal/decisioncache/metrics.go:19`; set to 1 on arm, 0 on disarm and at construction; not registered in mode `off`) |
| `alaa_authz_decision_cache_token_rollback_total` | counter | `authz-sidecar` | scope tokens read back at the value before the latest one (A, B, then A: a failover, restore or replay in the shared Redis that can undo a clear), by `scope` (`project`, `subject`, `global`); observation only, serving is unchanged | emitted in mode `redis` only (`authz-sidecar` `dd02250`: `internal/decisioncache/metrics.go:18,23-25,87-90,123-127`; `internal/decisioncache/cache.go:610-644`); not a `rejected_total` reason |
| upstream OpenFGA families (pointer) | upstream | `authz-openfga` | the engine adds no metric of its own; upstream names stay, per the prefix rule. Load and capacity evidence uses `openfga_request_duration_ms`, `openfga_datastore_query_count`, `openfga_dispatch_count`, `grpc_server_handled_total`, `process_cpu_seconds_total`, `process_resident_memory_bytes`, scraped on port 2112. PgBouncer exports nothing (no exporter, no `stats_users`); the interim pooler signal is `pg_stat_activity` | `authz-openfga: docker-compose.yml:39`, `Dockerfile:8`, `scripts/openfga/delivery.py:624`; `docs/handoffs/mesh-145d79be-registry-inventory.md` section B |

The `entitlement-projector` service is retired (owner decision D-AP-12; repository retired 2026-11-01). It emitted no
family of its own, and its former receipt and executor series do not exist in `entitlement-api`; the receipt
metrics were removed with the receipt transport (D-CT-6). Reflector tuple writes are observed through the
`alaa_entitlement_projection_reflector_*` families above and the shared `alaa_queue_*` names.

### `alaa_gateway_totp_proof_verifications_total`: its label, and where it is produced

The two `auth` TOTP rows above cover the half of step-up that `auth` runs. The gateway half —
verifying the proof a client retries with — had no counter at all, so a signing-key rotation showed as a
rising counter on `auth` only if codes were also failing there, while the gateway's `invalid_signature`
spike was reachable by log search alone. This row is the gateway half.

- **Labels: `status`, `service`, `env`.** `status` is the proof-verification outcome; its value set is the
  status vocabulary owned by `32-auth-totp-and-step-up-contract.md`, closed there and chosen by gateway
  configuration. Add no `route`, `user`, `project`, `purpose`, or proof-id label: the question this counter
  answers is fleet-wide, and the gateway log already carries `route`, `path`, `user_id`, `project_id`,
  `request_id`, and `trace_id` on the same line for the attribution half.
- **Increment rule: once per request that carried `X-TOTP-Proof`.** A request with no proof increments
  nothing, because counting those would restate `alaa_http_requests_total` under a second name.
- **Worst-case series: 19 status values x 1 `service` x 1 `env` = 19 per environment.** That is the
  eighteen rejection values closed in `32-auth-totp-and-step-up-contract.md` plus `validated`, and it
  excludes only `absent`, which the increment rule above never counts. It holds under attack traffic
  because nothing in the request can add a value to the label: every value is a `str()` literal in the
  gateway's own configuration. Recount it against that configuration whenever a status is added — the
  figure was 18 until `issued_in_future` shipped. Ceilings are `$alaa-observability-soc`,
  `references/30-quantitative-budgets.md`.
- **One counter, not two.** A separate failures counter would be `status != "validated"` on this one, and a
  second spelling of one measurement is what the registering rule above forbids. Keeping `validated` in the
  label is also what gives a rejection rate its denominator.
- **Produced by the Vector pipeline, not by HAProxy.** The path is a `log_to_metric` transform in the
  gateway repository's `observability/vector/gateway-vector.yaml` over the `totp_proof_status` field of the
  gateway request log, exported through a `prometheus_exporter` sink. HAProxy's own Prometheus endpoint
  cannot produce it — `totp_proof_status` is a per-transaction variable, not a stats counter — and the
  metrics that endpoint does emit keep their upstream names under the prefix rule above.

## Reserved and owed names

A name here is registered and is not emitted by any service today. Registered means no other service may
reuse the name for a different measurement; it does not mean the metric exists.

| Metric | State | Note |
|---|---|---|
| `alaa_auth_token_validation_failed_total` | reserved | Named by this contract before the registry existed; `auth` does not emit it. Either `auth` emits it or the row is removed through the deprecation procedure. Do not build an alert on it. |

## Names that exist today and are non-conforming

Each row names what the metric becomes. These are the fleet's current drift, recorded here so an agent
reading a neighbour's code does not copy the wrong spelling.

| Current name | Repository | Becomes |
|---|---|---|
| `entitlement_http_requests_total`, `entitlement_http_request_duration_seconds` | `entitlement-api` api, `internal/observability/metrics.go:93,100`; labels `route`, `method`, `status_class` | the `alaa_http_*` baseline names above, with `http_route`, `service`, `env` |
| `entitlement_http_shed_total` | `entitlement-api` api, `internal/observability/metrics.go:91`; labels `reason` (`overloaded`, `deadline_exceeded`) and `cause_class` (`admission`, `deadline`, `pooler`, `pool_wait`, `server_limit`, `transport`; anything else `other`) | owed rename; no conforming shed family is registered yet, so propose one before renaming |
| `entitlement_grpc_requests_total`, `entitlement_grpc_request_duration_seconds` | `entitlement-api` api gRPC listener, `metrics.go:108,115` | `alaa_dependency_requests_total` and `alaa_dependency_request_duration_seconds` with a `dependency` label, or registered `alaa_grpc_*` rows if the gRPC surface needs its own family |
| `entitlement_mq_publish_total`, `entitlement_mq_publish_duration_seconds`, `entitlement_mq_consume_total`, `entitlement_mq_retry_total` | `entitlement-api`, `metrics.go:137-159`; publish in api and projection-worker, consume in projection-worker; retry only in expansion-worker, not exposed | `alaa_queue_messages_published_total`, `alaa_queue_message_duration_seconds`, `alaa_queue_messages_consumed_total`, `alaa_queue_retries_total` |
| `entitlement_expansion_jobs_total` (gauge of expansion jobs by `job_type`, `result`) | `entitlement-api` api, `metrics_collectors.go:52` | unmapped; a gauge cannot carry `_total`, and no registered name exists yet |
| `entitlement_mq_queue_depth`, `entitlement_mq_dlq_depth` (gauges of ready depth per live queue and per `.dlq`) | `entitlement-api` api and projection-worker, `metrics_collectors.go:98,104` | unmapped; no registered name exists yet. The `entitlement.reconciliation` series is that queue's only backlog signal |
| `authz_sidecar_authz_requests_total`, `authz_sidecar_authz_request_duration_seconds`, `authz_sidecar_authz_requests_in_flight` | `authz-sidecar`, `internal/observability/metrics.go:52-72` | the `alaa_http_*` baseline names above; the sidecar already emits a conforming `alaa_http_requests_in_flight` for admitted requests only (`metrics.go:110-116`) |

`entitlement-api` gap: only the api and projection-worker roles build a registry and serve `/metrics`. The
expansion-worker role builds none, so every family marked "not exposed" above records nothing, and renaming
it changes nothing observable until that role exposes `/metrics`
(`entitlement-api: internal/app/expansion_runtime.go`). The legacy outbox relay and its `entitlement_outbox_*`
series are removed.
Neither `entitlement-api` (`internal/observability/metrics.go:81`) nor `authz-sidecar`
(`internal/observability/metrics.go:35,119-129`) registers the Go runtime or process collectors the Worker and
runtime section expects.

## The mechanical check, and what it cannot reach

A registry nothing checks goes stale, so one exists. `scripts/validate_sohrab_skill_pack.py` in the skills
repository fails when a metric name matching `alaa_[a-z0-9_]+` appears anywhere in this skill's reference
files and has no row in this file, and fails when a broker exchange or queue name appears in a reference
file and has no row in `23-queue-and-exchange-registry.md`. Run it from the skills repository root with `python3 scripts/validate_sohrab_skill_pack.py` and read the
lines containing `no row in`; those are the registry failures. The pack carries unrelated pre-existing
failures from other skills, so a non-zero exit alone does not mean a registry failure, and an empty
`no row in` set is the passing condition for this check.

What that check proves: this skill cannot name a metric or a queue it did not register. What it cannot
prove: that a **service repository** emits only registered names, because the skill repository cannot read
the service repositories. Closing that half needs a check inside each repository, and the shape it takes per
runtime is already available:

- Go services on the `alaa-go-chi` kit have `contracttest.AssertMetricNamesStable`, which gathers from the
  live Prometheus registry and fails on an unexpected or missing family. Extending it with the registered
  name set is the smallest change that closes the Go half of the fleet at once, and it belongs in the kit
  rather than in each service, per the kit-prefix rule above.
- Laravel services with a metric-name catalogue class — `comment`'s `MetricCatalog.php`, `auth`'s
  `MetricsRegistry.php` — can assert in a test that every name the catalogue declares matches
  `^alaa_[a-z0-9]+(_[a-z0-9]+)*$` and appears in a committed copy of the registered set. `content` has
  `app/Support/Observability/MetricNames.php` for the same test. `entitlement-api` has no single catalogue
  file, so it needs one before the check can be written; that is a prerequisite, not an excuse.

Until those land, the fleet half of this registry is enforced by review, and review is why the drift table
above exists.
