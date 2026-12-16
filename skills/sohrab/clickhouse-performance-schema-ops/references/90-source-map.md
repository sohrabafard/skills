# Source map and freshness

Official ClickHouse documentation and the behaviour of the floor binary outrank blogs, talks, issue
threads, forum answers, and this skill. When they disagree with this file, this file is wrong;
correct it.

Use a community source only to form a hypothesis about an observed failure. Confirm it against a
page below or against evidence from the server in front of you before it becomes a recommendation,
and say which one confirmed it.

## Fetch a current page before you answer when the task involves

a ClickHouse version number or the word "latest"; ClickHouse Cloud versus self-managed behaviour; a
default value this file does not list; merge-tree settings; object or tiered storage; async inserts;
lightweight deletes or updates; mutations; projections; materialized views; TTL; replication or
Keeper; security, roles, or grants; or a system table or setting this skill does not name.

## Release evidence

The owner selected **26.11 stable** on 2026-12-16, replacing 26.8 LTS. The tested linux/amd64
Docker Hardened Image (DHI) was
`dhi.io/clickhouse-server:26.11@sha256:7926e0d19ebd5cdf86693aee5f232f106d46501d8a73b738cc5911a1fd5915b0`.
Its client and server reported [26.11.21.36 stable](https://github.com/ClickHouse/ClickHouse/releases/tag/v26.11.21.36-stable).
Record the approved digest and `SELECT version()` per node. A local image proves neither deployment
nor Nexus availability. If the approved registry lacks the digest, request import from its owner.
Never substitute a public pull. Recheck the patch and digest on each owner-approved change.

### DHI runtime check

Observed on this digest on 2026-12-16 with no network or mounted data. The image starts
`/entrypoint.sh` as UID/GID 1001:1001. Bash and `clickhouse-client` ran. The image PATH lacked
`curl`, `wget` and `grep`. Use a native `SELECT 1` for SQL readiness. Check HTTP separately
from an approved client when the writer uses HTTP. Test data, log, config and init-script
permissions as the image user on disposable paths before changing an Alpine-based deployment.
A static Linux binary does not supply shell tools or grant write access.

Recheck the binary with the approved local digest in `IMAGE`:

```bash
docker run --rm --pull=never --network none --entrypoint clickhouse "$IMAGE" local --tmp \
  --query "SELECT version(); SELECT name, default, value, changed, tier FROM system.settings WHERE name IN ('async_insert','join_algorithm','query_plan_optimize_join_order_algorithm','use_columns_cache','allow_experimental_shuffle_query')"
```

Since 26.11, `clickhouse local` persists data by default. Use `--tmp` for independent probes.
For a migration fixture, give one process at a time an explicit disposable `--path`.

## Defaults at the floor

Read on 2026-12-16 from `system.settings`, `system.merge_tree_settings` and
`system.server_settings` with `clickhouse local --tmp`. Compare `default` with `value` under the
actual identity and inspect table overrides and `compatibility`. These are binary defaults,
not measured throughput, deployment settings or recommended limits.

| Setting | Default | Kind |
| --- | --- | --- |
| `async_insert`, `wait_for_async_insert` | `1`, `1` | query |
| `async_insert_busy_timeout_max_ms`, `async_insert_max_data_size` | `200`, `10485760` | query |
| `deduplicate_insert`, `deduplicate_blocks_in_dependent_materialized_views` | `enable`, `1` | query |
| `non_replicated_deduplication_window` | `0`, which disables deduplication | merge-tree |
| `replicated_deduplication_window`, `replicated_deduplication_window_seconds` | `10000` blocks, `3600` s | merge-tree |
| `replicated_deduplication_window_for_async_inserts`, `…_seconds_for_async_inserts` | `10000` blocks, `604800` s | merge-tree |
| `insert_quorum`, `insert_quorum_parallel`, `select_sequential_consistency` | `0`, `1`, `0` | query |
| `max_execution_time`, `max_result_rows` | `0`, `0`: no limit | query |
| `result_overflow_mode`, `timeout_overflow_mode` | `throw`, `throw` | query |
| `parts_to_delay_insert`, `parts_to_throw_insert`, `max_parts_in_total` | `1000`, `3000`, `100000` | merge-tree |
| `max_bytes_to_merge_at_max_space_in_pool` | `161061273600` (150 GiB) | merge-tree |
| `allow_dimensions_outside_sorting_key` | `0` | merge-tree |
| `materialized_views_populate_atomically` | `1` | query |
| `lightweight_deletes_sync`, `mutations_sync` | `2`, `0` | query |
| `lightweight_mutation_projection_mode`, `deduplicate_merge_projection_mode` | `throw`, `throw` | merge-tree |
| `max_insert_threads` | `auto` | query |
| `default_replica_path`, `default_replica_name` | `/clickhouse/tables/{uuid}/{shard}`, `{replica}` | server |
| `distributed_ddl_output_mode` | `throw` | query |
| `to_start_of_interval_preserves_argument_type` | `1` | query |
| `join_algorithm` | `direct,hash,ie_join` | query |
| `query_plan_optimize_join_order_algorithm` | `dpsub,greedy` | query, Beta |
| `use_columns_cache`, `allow_experimental_shuffle_query` | `0`, `0` | query, Experimental |

The floor binary lists every `Replicated*MergeTree` engine and the `Replicated` database engine. It
lists no `SharedMergeTree`; that engine is ClickHouse Cloud only.

## Migration from 26.8 and later upgrades

Read each intervening release in the [2026 changelog](https://clickhouse.com/docs/resources/changelogs/oss/2026)
and follow the [upgrade guide](https://clickhouse.com/docs/operations/update) (checked 2026-12-16).
Inventory schema, settings, grants, disks, clients and server versions. Before rollout, rehearse a
restore and compare a fresh target with a disposable copy upgraded from the deployed patch under
`80-proof-and-validation.md`. Upgrade Keeper separately.
Minimize mixed versions. Stop on failed attach, login, writes or parity. Defer new feature use
until all nodes pass. After using them, do not assume an old binary can reopen new data.
Recover through the operator's tested restore and replay path.

| Line | Check before the upgrade |
| --- | --- |
| 26.9, 2026-09-21 | Retire legacy analyzer configuration. Migrate CatBoost calls in stored keys, indexes, expressions and views, and remove old model privileges from every grant store and access backup. Replace removed `WINDOW VIEW` syntax. Implicit MergeTree column compression becomes size-dependent at write time; verify network codec and column compression separately. If a persisted key, index or TTL uses a tuple subcolumn extracted from `Variant`, `Dynamic`, `Nullable(Tuple)` or an untyped JSON path, preserve its prior type before the first startup with `allow_nullable_tuple_in_extracted_subcolumns=0` or the documented default-profile compatibility setting; a late change does not reattach detached parts. Check the `Enum8` log-column migration for collectors. `REFRESH … APPEND INCREMENTAL` becomes available for one plain MergeTree source; check its block-number and block-offset settings and prove refresh progress and reconciliation after a failed refresh before you choose it. |
| 26.10, 2026-10-22 | Enable the analyzer on every old node before mixed-version queries. Check named-collection overrides, SQL-user login constraints, definer grants and the package seccomp policy before startup; effective settings constraints can refuse a login, so prove login and grants for the migration, writer and reader identities. Check bucketed `system.metric_log`, renamed span-log metadata and rotated tables against collectors. Review join spill thresholds, aggregate and array result semantics, and expression skip indexes on merging engines. `input_format_null_as_default=0` rejects JSON null for a non-nullable numeric column, and `ALTER ADD/MODIFY COLUMN` honours `data_type_default_nullable`. Query-time `FINAL` on `SummingMergeTree` keeps rows whose summed columns are all zero, while merges still remove them; filter after summing if the result contract excludes all-zero groups. A TTL reset recomputes dependent `MATERIALIZED` columns; an undefined result can block the TTL merge. Mutation validation is unconditional. `--ignore-error` can report SQL failures on stderr and still exit successfully. Added 2026-12-06: `uniq` gains state version `1` ([PR #115393](https://github.com/ClickHouse/ClickHouse/pull/115393), a 26.10 Bug Fix changelog entry, merged 2026-10-05, read 2026-12-06), which "is spelled out in fresh state types and pinned at DDL time", while "the default version stays `0` so unversioned persisted data keeps its layout". Observed 2026-12-06 on an employer server at 26.10.6.18, official statement unconfirmed: `system.columns` reports `AggregateFunction(1, uniq, String)` where the same DDL reports `AggregateFunction(uniq, String)` on 26.8, and the `wa` schema drift check failed on it. Compare such a type through the normalization rule in `80-proof-and-validation.md`. |

### 26.11 checks for WA

Use the [release overview](https://clickhouse.com/blog/clickhouse-release-26-11) for candidates
and the changelog above for breaking changes. Examples use `wa` at `94b8f99`, checked 2026-12-16,
in `<repo>/clickhouse/ddl/002_agg.sql` and `<repo>/scripts/converge_clickhouse.sh`.

- Check outbound TLS hostnames against certificate SANs, including secure native clients and Keeper.
  Test the actual endpoint. Correct a mismatch before rollout. Check storage policies for disks
  sharing a directory and writable `table_disk` paths for overlap before the first attach.
- Run schema checks as the DDL identity. Schema fields in `system.tables` require `SHOW COLUMNS`.
  Dependency visibility needs `SHOW TABLES` on referenced tables. Test the creator's privileges
  for functions in keys, TTL, skip indexes and projections. Never widen the reader to fix DDL.
- Inventory `toStartOfInterval`, `time_bucket` and `date_bin` in persisted keys and rollups.
  Compare types and boundary values before attach. For an incompatible existing key, test
  `to_start_of_interval_preserves_argument_type=0` before startup with the operator.
  Do not rewrite WA's `toStartOfHour(receipt, 'UTC')` by analogy or switch receipt to event time.
- The default JOIN planner tries cost-based reordering. The algorithm setting still reports Beta.
  Compare `wa_agg.projection_completeness_v1` with missing receipts, duplicates and unmatched
  sources. Check result parity first, then `EXPLAIN`, read bytes, peak memory and latency on the
  same fixture. A new `HashJoin` label alone proves no speedup. `parallel_hash` now aliases `hash`.
- Test the experimental Parquet columns cache only on separate synthetic export scans. Compare
  cold and warm runs with memory cost. It proves nothing for a native rollup. Experimental
  `SHUFFLE` sampling cannot establish exact counts, tenant isolation or complete reconciliation.

### 26.11 probes

Observed on the digest above on 2026-12-16. Repeat with synthetic data before relying on them.

- A fresh `AggregateFunction(uniq, String)` column showed `AggregateFunction(1, uniq, String)`.
  Reopening a copy of a 26.8.39.19 local data directory on 26.11 kept the unprefixed type.
  With one tenant, `uniqMerge` over IDs 0 and 1 returned 2, then 3 after inserting 1 and 2.
  This tests one state layout, not a server restore. Apply the comparator in `80-proof-and-validation.md`.
- Two views calling the same parameterized view with `n=7` and `n=8` produced identical
  `system.tables.as_select` text with `[HIDDEN]` but returned 7 and 8. Test WA view outputs too.
- For `toDateTime64('2026-01-01 01:23:45', 3, 'UTC')`, check `toTypeName` after rounding to
  one hour with `toStartOfInterval`. The default preserved `DateTime64(3, 'UTC')`. Setting the
  flag to zero returned `DateTime('UTC')`, as did `toStartOfHour` with defaults.
- Replay the same synchronous block twice, one event per tenant. Plain MergeTree without a
  window stored both copies. With a 100-block source window and no target window, per-tenant
  raw count, `countMerge` and `uniqExactMerge` were 1, 2 and 1. With both windows set to 100,
  they were 1, 1 and 1. Size each window from traffic. Verify the real writer separately
  under `30-ingest-and-parts.md` and the [retry guide](https://clickhouse.com/docs/guides/developer/deduplicating-inserts-on-retries).

## Claims this skill states, and the source of each

Rows without a date were reviewed 2026-07-26. Re-read and date the source before you rely on a
version-sensitive claim.

| Claim | Source |
| --- | --- |
| `readonly=2` allows reads and setting changes and no DDL; a non-`POST` HTTP request runs read-only (2026-11-18) | https://clickhouse.com/docs/operations/settings/permissions-for-queries |
| filter-first primary-key columns; "4-5 [keys are] typically sufficient" | https://clickhouse.com/docs/best-practices/choosing-a-primary-key |
| partitioning is a data-management technique; "fewer than 100 - 1,000 distinct values"; parts never merge across partitions | https://clickhouse.com/docs/best-practices/choosing-a-partitioning-key |
| a `Nullable` column "creates a separate column of `UInt8` type"; `LowCardinality` suits "fewer than approximately 10,000 unique values" | https://clickhouse.com/docs/best-practices/select-data-types |
| "at least 1,000 rows, and ideally between 10,000–100,000 rows"; "around one insert query per second" | https://clickhouse.com/docs/optimize/bulk-inserts |
| `wait_for_async_insert=0` gives "no guarantee the data will be persisted" | https://clickhouse.com/docs/optimize/asynchronous-inserts |
| plain `MergeTree` deduplicates nothing until its window is positive; a retry must repeat the same data, order and settings; dependent views deduplicate (2026-11-18) | https://clickhouse.com/docs/guides/developer/deduplicating-inserts-on-retries |
| view security, definer privileges, partial insert failure, atomic population prerequisites (2026-11-04) | https://clickhouse.com/docs/reference/statements/create/view |
| native-client environment credentials (2026-11-04) | https://clickhouse.com/docs/concepts/features/interfaces/client |
| per-replica mutation completion and `finish_time` (2026-11-04) | https://clickhouse.com/docs/reference/system-tables/mutations |
| mutations "rewrite entire data parts", "can't be rolled back once submitted" | https://clickhouse.com/docs/best-practices/avoid-mutations |
| `OPTIMIZE FINAL` merges "all active parts into a single part", ignores the merge-size safeguard, and suits only "finalizing data before freezing a table or exporting" | https://clickhouse.com/docs/best-practices/avoid-optimize-final |
| projection and materialized-view capabilities and limits | https://clickhouse.com/docs/managing-data/materialized-views-versus-projections |
| lightweight `DELETE` marks rows through `_row_exists` and removes them at a later merge | https://clickhouse.com/docs/guides/developer/lightweight-delete |
| overflow mode `break` will "stop executing the query and return the partial result, as if the source data ran out" | https://clickhouse.com/docs/operations/settings/query-complexity |
| without Keeper "you can't create replicated tables, and any existing replicated tables will be read-only"; an `INSERT` throws while Keeper is unavailable and `SELECT` does not use it; which statements replicate; conversion by `ATTACH TABLE … AS REPLICATED` or the `convert_to_replicated` flag; default engine arguments (2026-11-18) | https://clickhouse.com/docs/engines/table-engines/mergetree-family/replication |
| Keeper runs standalone or "as an internal part of the ClickHouse server"; a 3-node cluster keeps working "if only 1 node crashes" (2026-11-18) | https://clickhouse.com/docs/guides/sre/keeper/clickhouse-keeper |
| the `Replicated` database replicates metadata only (2026-11-18) | https://clickhouse.com/docs/engines/database-engines/replicated |
| HTTP query parameters, credential headers, session rules, and "a HTTP 200 response code doesn't guarantee that a query was successful" (2026-11-18) | https://clickhouse.com/docs/interfaces/http |
| ClickHouse maintains no listed PHP client (2026-11-18) | https://clickhouse.com/docs/interfaces/third-party/client-libraries |
| quorum inserts and `select_sequential_consistency` requiring `insert_quorum_parallel` off (2026-11-18) | setting descriptions in `system.settings` of 26.8.39.19 |

## Stated without an official source

- That a materialized view does not fire for parts a replica fetches, and that two Keeper voters
  survive no loss, follow from the engine's insert-trigger and majority-quorum design. Neither was
  read from a page on 2026-11-18. Confirm the first on a disposable two-replica instance before a
  design depends on it.
- Async replay through the actual Vector sink into a plain MergeTree with a window remains
  unverified. Do not infer it from the synchronous fixture.
- Whether `result_overflow_mode = break` can return slightly more rows than `max_result_rows` is
  unverified; do not state it either way.
- The 26.10 observation above and [PR #127876](https://github.com/ClickHouse/ClickHouse/pull/127876)
  do not establish `SimpleAggregateFunction` spelling or every upgraded state type.
  Check the actual metadata on every replica.

## General landing pages

- Best-practices index: https://clickhouse.com/docs/best-practices
- MergeTree engine family: https://clickhouse.com/docs/engines/table-engines/mergetree-family/mergetree
- Data-skipping indexes: https://clickhouse.com/docs/optimize/skipping-indexes
- Query optimization: https://clickhouse.com/docs/optimize/query-optimization
- System tables: https://clickhouse.com/docs/operations/system-tables
- Changelog: https://clickhouse.com/docs/whats-new/changelog

## Repository sources this skill reads

`alaa-go-chi` for the Go read lane (`chkit/`, `configkit/keys.go`, `docs/CONSUMERS.md`), read at
commit `6abc1d4` on 2026-11-18. The ingest-pipeline repository `wa` for the data model
(`<repo>/clickhouse/ddl/`, `<repo>/vector/`, `<repo>/docs/DECISIONS.md`), read at commit `953dc32`
on 2026-11-18: the sink batch values, and decision sections 1, 3, 5, 10, 15.1, 29, 30 and 31. `wa`
moves faster than this skill; re-read a cited section before you repeat it. Read the source file,
never a summary of it. A decision log records what a team chose, and the code records what runs;
where they differ, the code is the fact and the difference is the finding.
