# Routing Matrix

Spawn only agents that materially reduce uncertainty or enforce a required authority boundary. The catalog is a menu, not a role quota.

## Default roles

- Non-trivial repository change: an implementation profile from Implementation routing below, or the Ent specialist route for Ent-owned work.
- Independent checks that a decision or floor in `verification-and-gates.md` requires: `alaa-verifier`.
- Independent ship-quality judgment that a decision or floor requires: `alaa-reviewer`.
- Behavior, API, configuration or operations changed: `alaa-documenter`, after review.

## Specification and evidence agents

| Role | Spawn when any of these holds | Skip when |
|---|---|---|
| `alaa-spec-analyst` | The request uses quality language that is not yet checkable ("make it robust"). Two competent readers would define "done" differently. A contract is implied but never stated. The goal bundles several outcomes that need separating before lanes can be drawn. | The request names the change, the files and the observable result. |
| `alaa-explorer` | The owner module or execution path is unclear. The task crosses unfamiliar packages or services. Tests and local conventions are not known. The lead would otherwise guess file scope. | Current context establishes the relevant paths and contracts. |
| `alaa-researcher` | A prior session, decision, file or shared contract must be recalled and verified. An external API, library or tool version controls correctness. Official docs or standards are needed. Sources disagree or current behavior may have changed. The task asks for an evidence-based comparison. | |
| `alaa-test-strategist` | Acceptance criteria are easy to satisfy superficially. Legacy behavior has weak coverage. Concurrency, retry, idempotency, migration, security or failure-mode testing matters. Test layer selection and flake control need design. | |

Name `/alaa-testing-strategy` in the test-strategist dispatch. Read it yourself when you decide a test layer, a double, a proof level or a scope tier.

## Planning profile selection

Before planning, separate missing facts from coupled design judgment, and retrieve or clarify the missing facts.

1. Dispatch `alaa-planner` for an advisory plan draft. Interacting uncertainties that the plan must resolve select a later fit row, never another role.
2. Select the planning model AND effort for the planning task through All-role task allocation below.
3. The lead may plan inline only when its effective controls match that recorded pair. Otherwise dispatch a compatible registered planner.
4. A planner draft is advisory. The lead ratifies it and persists the durable plan.
5. Before worker allocation, finalize the lane outcomes, scopes, exclusions, dependencies, decisions, and failure and invariant reasoning.

## Batch allocation

After workflow tasks, dependencies and consolidation decisions are finalized, allocate the ready plan once through All-role task allocation below.

- Before dispatch, record each role with its explicit model AND effort: evidence, planning, implementation, verification, review, specialist and documentation lanes.
- Compare the ready tasks so that no task inherits the complexity of the whole goal.
- Reopen allocation only for remaining work, at a material scope change, a fix follow-up or a lane return under step 4 of All-role task allocation. Reuse unchanged allocations and evidence.

## All-role task allocation

This orchestrator decides the task complexity, priority, model and effort for EVERY role. Before allocation, read `alaa-prompting-guide references/90-model-selection.md` and its `references/50-effort-and-thinking.md`; they inform the decision and assign no default pair to a role.

Role identities are compatibility identities: a role name selects neither control. Every pair preserves the role's tools, skills, verdicts and independent gates.

1. **Ground the task.** Establish each task's scope, acceptance, settled and open decisions, and remaining reasoning need. Retrieve missing facts. Repair context, specification or tool failures before you attribute a shortfall to model capacity.
2. **Apply eligibility, then set the priority.** Apply canonical eligibility: exclude gpt-6-sol, gpt-6.1-sol, gpt-6-astra and gpt-6.2-astra ordinarily even if available. Current-family selection never upgrades a suitable Luna or Terra pair to Sol. When the current Sol or Astra is missing, require an exact eligible realization or block the affected lane; never fall back to a historical model. Record an explicit user legacy exception separately; ordinary eligibility stays disabled. Use the balanced default priority; priority is not an effort value. Deviate only on an explicit user priority or model choice, or a documented task-based reason.
3. **Select the pair that fits.** Record two facts for each lane. Then read the model AND effort pair for EVERY role from the fit table, the rule-writer included.
   - **Judgment left to the lane** selects the model: the decisions that the lane must still make after the plan and the dispatch settled the rest.
   - **Search and length** selects the effort: how far the lane must search, how long it runs, and whether a cheap check shows a wrong result.

   | Judgment left to the lane | Model | Short and fully specified | Ordinary | Long, multi-file, strict or hard to verify | Hardest long-running work, with a recorded measured gain | Support in `90-model-selection.md` |
   |---|---|---|---|---|---|---|
   | None: an exact transformation that meets the mechanical predicates of Implementation routing | `gpt-6-luna` | `low` | `medium` | `high` | reclassify | Official row *Make small edits to existing files*: *Ordinary* is its balanced cell |
   | Bounded local decisions with a discriminating check. This row applies only when every bounded-suitability predicate below is recorded for the lane; otherwise the next row applies | `gpt-6.1-terra` | `low` | `medium` | `high` | reclassify | Official row *Fix a well-scoped bug*: its balanced cell is Terra `low`, the *Short* cell, and its *More usage* cell is Luna `low`. *Ordinary* is the guide pair Terra `medium` for "focused fixes you can verify". *Long* is local policy |
   | Grounded everyday decisions: known patterns, explicit contracts and acceptance | `gpt-6.2-sol` | `low` | `medium` | `high` | `xhigh` | Official rows *Build application features* and *Update or debug existing software*: *Ordinary* is their balanced cell |
   | Coupled or cross-boundary unresolved decisions | `gpt-6.2-sol` | reclassify | `medium` | `high` | `xhigh` | *Ordinary* is local policy, not a vendor row. Nearest row: *Update or debug existing software*. *Long* and the last column follow the GPT-6.2 guide: `high` to trace one suspected cause across several systems, `xhigh` when several causes can interact |
   | Judgment-dense work that no check can catch | `gpt-6.2-sol`, or the exceptional model under the last row | reclassify | reclassify | `high` | `xhigh` | Local policy, by analogy with *Adapt existing content* |
   | Exceptional model, on ANY role, only on the evidence below this table | `gpt-6.3-astra` | `low` | `medium` | `high` | `xhigh` | An official row whose cell at the selected priority names Astra, for example *Create a high-quality, complex deliverable* and *Build polished applications*: take that cell; an `xhigh` or `max` cell also needs a recorded measured gain. Otherwise local policy from the guide pairs for Astra |

   - **A lane that implements nothing.** An evidence or research lane whose question, sources and return form are given takes the *Grounded everyday decisions* row. When the return of that lane is a decision between options or a verdict on a disputed fact, and not a report of what the sources say, the lane starts in the *Long* column: `high` is the balanced cell of the official row *Research decisions and verify facts*. For one short, fully specified fact check it takes *Ordinary*. This is local policy: the selector asset of 18 November 2026 said that higher effort is not required for every fact check, and the current asset carries no rationale for that row. It moves right only with the recorded measured gain. A review lane takes the row of the hardest decision in the scope it reviews, never a later row because it is a second lens. The rule-writer takes the row of the text it rewrites.
   - **Effort within a model.** Start at the *Ordinary* cell, unless the research rule above names *Long*. The last column of the row states the support of each cell: an official balanced cell, a guide pair or local policy. Move one column right for a long, strict or unverifiable lane: more than one working session of the lane, more than about ten files that depend on each other with no cheap discriminating check over them, or a result that no check can catch. Move one column left for a short, fully specified lane (a few steps, each named in the dispatch), or for one of many similar short lanes. A cheap discriminating check over an enumerated scope keeps a lane in *Ordinary*, whatever its file count. `max` needs the same recorded measured gain as the last column. Never dispatch a lane at `ultra`: at `ultra` Codex starts subagents on its own (`alaa-prompting-guide references/12-gpt-6.md` *Delegation and Ultra*), and a lane starts no subagent.
   - **Effort support.** Every cell that the row does not call official is local policy: one step from *Ordinary*, reasoned from the nearest official row and the [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) page (read 2026-12-15). It is not a vendor recommendation. For a long migration in the *Grounded everyday decisions* or *Coupled or cross-boundary unresolved decisions* row, *Long* is the balanced cell of the official row *Migrate an app or service*.
   - **Reclassify** marks two facts that contradict each other. Recheck both facts against the lane record, correct the one that the record does not support, then read the table again.
   - **Exceptional model.** It needs one of these, recorded before dispatch:
     - an exact official recommendation for the task and priority that the canonical owner supports, recorded with the remaining reasoning need and the rejected cheaper or decomposed alternatives;
     - applicable documented inadequacy of the strongest non-exceptional model of the table at `high` effort or above, established after context, specification and tool correction and after decomposition was considered;
     - an explicit user selection.

     A repairable defect or an imagined insufficiency is not model inadequacy. A model mention alone is not a selection instruction.
   - **A pair that misses the lane in either direction is a defect.** Correct it before dispatch, unless a recorded reason selected it: an explicit user choice, the actual failed fit predicate or stronger task-specific evidence, such as a lane return under step 4. Titles, volume, priority labels and whole-goal complexity are not failed predicates. Apply no quotas.
     - *Too strong:* a model from a later row than the lane's own, or an effort column right of the lane's own. Role title, sensitivity, duration, whole-goal labels and a second independent lens alone never select a frontier or stronger model. Independence comes from context and authority, not model diversity.
     - *Too weak:* a model from an earlier row than the lane's own, or an effort column left of the lane's own; a cheap pair chosen while a fit predicate fails. Cost, volume and file count alone never select a weaker model or effort.
   - **Bounded suitability.** A task has bounded suitability only when it has all of these: an explicit outcome, a finite named scope, grounded local contracts/known invariants, a known pattern or causal path, settled cross-boundary decisions, bounded local discretion and a discriminating check. Non-bug semantic work needs no reproduced failure. The mechanical and bug branches keep their own predicates below.
   - Justify model and effort separately. Within a model, an explicit user priority picks the effort only when the lane's search and length fact admits two adjacent columns: take the lower-cost or the higher-quality cell. This is local policy. In the *Bounded local decisions* row, an explicit user cost priority also selects `gpt-6-luna` at the same column, the official *More usage* cell: record it as the user's choice, which is not a too-weak pair.
   - Select directly. Use no mandatory trial ladder, synthetic experiment or replay.
4. **Use what returned lanes show.** When a lane returns in one of these two ways, adjust the pair of the remaining work only:
   - A lane returned light or incomplete, and its dispatch was specific: raise one step for its remaining scope and for the remaining similar lanes. For a search shortfall (a skipped search, an early stop or a skipped check), raise the effort one column. For a judgment shortfall (a wrong or missing decision), raise to the next stronger model in the table; when the next row names the same model, raise the effort one column instead. A Luna lane of the *Bounded local decisions* row raises to Terra at the same column. Raise to the exceptional model only after a shortfall at `high` effort or above, with its evidence. A raise into the last column still needs its recorded measured gain.
   - A lane finished trivially on a model above the first two rows, or at `high` effort or above: lower the pair one step for the remaining similar lanes, when every fit predicate of the lower cell is recorded for them.
5. **Record the allocation** once, as one line for each lane, in the workflow plan, or in the dispatch's `<task_controls>` when no durable plan is admitted: the role, the selected model AND effort, and the fit-table row and column that selected them. Add the reason for a priority that departs from the default or for a departure from the table, and the evidence for an exceptional model. A bounded standalone delegation needs no full pipeline and no workflow artifact solely for model selection.
6. **Realize the pair.** Before EVERY dispatch, follow `model-effort-policy.md`. Unknown serving identity is a reporting limit, not evidence of a control mismatch and not a reason for paid calibration.

### Codex Terra eligibility

`gpt-6.1-terra` is the model of the *Bounded local decisions* row, and every Terra pair needs each bounded-suitability predicate above. A lane in a later fit row never takes a Terra pair, whatever official row its task matches. When the task of a bounded lane is an official row that names Terra at the selected priority, for example *Find visible controls in an app* and *Update specified records in an app*, take that official cell and record it. Verify the exact host model/effort pair.

## Ent specialist route

For Ent or PostgreSQL work owned by /alaa-ent-go-orm-db, select `alaa-ent-specialist` for the affected lane through the catalog's External companion admission. Resolve its lane mode through `alaa-ent-go-orm-db references/85-specialist-delegation.md`. A review lane is read-only and independent of the work it reviews. Preserve the inherited cadence and the required correctness, verification and specialist gates.

## Implementation routing

Choose directly from the completed lane record; no mandatory sequence of attempts applies. The owned files select the role identity through Stack-bound roles below. The two fit facts of All-role task allocation select the pair and no role identity. Copy the admission predicates you verified into the dispatch; the lane rechecks them before editing.

Admit a lane to the mechanical branch, fit row *None*, only when ALL of these are recorded before dispatch:

- the exact transformation and its exclusions;
- a finite, explicitly enumerated scope of existing files;
- the expected result;
- a settled design with no semantic discretion;
- a known pattern;
- cheap discriminating checks that detect wrong, incomplete or out-of-scope results.

File count alone neither qualifies nor disqualifies a task. Ambiguous matches, undefined scope or design changes fail admission.

Admit a lane to the bounded semantic branch, fit row *Bounded local decisions*, only when every All-role bounded-suitability predicate and cheap discriminating checks are recorded. Non-bug local decisions qualify. Allocate its pair separately; the row's Terra pair is the candidate. Unresolved cross-boundary design, consistency or trust fails admission.

Admit a lane to the bug branch, in the same fit row, only when the plan records a reproduced failure, a traced local causal path, explicit expected behavior, bounded scope and semantic discretion, and a discriminating regression oracle. Its search and length fact selects the effort column. Unresolved design of cross-boundary contracts, trust, shared state or consistency fails admission.

These branches are uncalibrated workload admissions. Priority or a model preference never waives fit or independent gates. If fit ceases, stop dependent work, preserve valid edits and return the remaining scope for reclassification. Require no lightweight trial and no replay of completed work. No branch expands command authority.

Apply the exceptional model admission above only when the selected task pair is exceptional, and record its evidence before dispatch. Return missing facts, unavailable tools and unresolved product intent to their owners. An unresolved decision alone never establishes model inadequacy.

### Stack-bound roles

A stack-bound role is an implementation authority identity bound to one stack family. It carries the owning skills of that stack and changes no tool, verdict or independent gate. Decide the family from the repository manifests and the owned file types, never from the repository name.

| Owned files | Role |
|---|---|
| PHP or Laravel code, migrations and their tests | `alaa-implementer-laravel` |
| Vue or Quasar frontend code in TypeScript or JavaScript, and its tests | `alaa-implementer-frontend` |
| Go code and its tests, except work on the Ent specialist route | `alaa-implementer-go` |
| HAProxy configuration and the Lua that HAProxy runs | `alaa-implementer-haproxy` |
| Dockerfile, Compose or Swarm stack, runtime-kit inputs, Helm chart, Kubernetes manifest or GitLab pipeline, with the shell scripts and Makefiles they call | `alaa-implementer-delivery` |
| Any other stack, such as Ansible, a standalone Makefile or shell script, or another language | `alaa-implementer` |

- Every fit row runs on the role of its stack, the mechanical branch, the bounded branches and an exceptional pair included.
- A file of another family is incidental when no acceptance criterion of the lane is about it and the lane's own change forces its change, such as a route registration, a configuration key or a fixture. An incidental file stays in the lane only when the lane record lists it by path. Name its owning skill in the dispatch as a call.
- Split a lane that owns files of two families when the parts are independent. Otherwise dispatch `alaa-implementer`.
- For `alaa-implementer`, name the owning skill of each owned surface in the dispatch as a call: /alaa-bash-shell for a shell script, /alaa-makefile for a Makefile, /ansible-generator for a new Ansible file and /ansible-validator for an edited one.
- Resolve the owning skills of any other stack through `alaa-workflow references/companion-routing.md`.
- When a stack-bound role is not available in this session, do not block the lane for that reason. Record `alaa-implementer` as the registered profile, with the unavailable role as its reason. Dispatch it and name the stack's skills in the dispatch as calls. This fallback replaces only the role identity; the pair rules still apply.
- A plan or an issue that names a retired implementation identity maps to the role of its owned files. A retired planner identity maps to `alaa-planner`. A retired reviewer identity maps to `alaa-reviewer`. The recorded pair stands.

### Reassignment

Reassess remaining work only at the initial assignment, a material scope change, a fix follow-up or a lane return under step 4 of All-role task allocation. Before you replace a writer, apply the stopped-writer recovery in `alaa-workflow references/workspace-and-integration.md` and retire its assignment. Hand off the remaining scope, acceptance criteria and evidence. Never overlap writers or replay completed work.

## Correctness review depth

Select the deep route when review involves complex interactions among subsystems, a broad failure impact, or documented insufficiency of the standard review. Both routes use `alaa-reviewer`; select its model AND effort through All-role task allocation. Record the trigger and select one profile per scope. When you replace an insufficient standard review, retire that assignment and pass its evidence to the deep route. Never run the two reviews concurrently.

## Specialist gates

`verification-and-gates.md` decides whether a holding trigger dispatches its gate, and schedules the judgment at the declared review boundary.

| Gate | Trigger |
|---|---|
| `alaa-instruction-reviewer` | Prompts, skills, agent definitions or repository instructions change behavior, authority, routing or wording that controls another agent. This gate does not replace correctness review of scripts or generated artifacts. |
| `alaa-architecture-critic` | Cross-cutting design: public contracts, service boundaries, consistency models, concurrency, caching semantics, distributed workflows. Also the three `/alaa-system-design` triggers: the change moves which component writes a piece of data, adds or removes a dependency between two components, or creates a new deployable unit. Any of the three requires a design pass in Stage A even when no contract shape changes. Record the trigger and the design before implementation. Skip it for a local bug fix whose contract and ownership are established. |
| `alaa-api-contract-reviewer` | A public HTTP or RPC endpoint, event or message schema, shared DTO, SDK surface or persisted serialization format changes shape. A contract change discovered during implementation reopens the affected plan and gate. Skip it when the change is internal to one module and no consumer outside it can observe the difference. |
| `alaa-security-reviewer` | Authentication or authorization, tokens and sessions, secrets, untrusted inputs, upload and download, query or command construction, serialization, webhooks, payments, cryptography, tenant isolation or privileged operations. |
| `alaa-migration-guardian` | DDL, constraints, defaults, nullability, index creation, data backfills, format transforms, cleanup or deletion, compatibility windows or production data movement. |
| `alaa-dependency-auditor` | A dependency is added, upgraded, removed or replaced, a lockfile changes outside a scoped upgrade lane, or a transitive tree shifts materially. |
| `alaa-accessibility-reviewer` | New or changed user-visible interface: components, forms, dialogs, navigation, tables, and any flow a user completes with a keyboard or a screen reader. |
| `alaa-browser-qa` | User-visible browser behavior. Require an exact URL, environment and scenario. |
| `alaa-performance-profiler` | Only a measurable question with a comparable baseline and a budget; never generic optimization advice. `/alaa-algorithms-data-structures` owns the budget. State it during implementation planning when the change adds a loop, query, fan-out, batch, export or in-memory collection that grows with tenants, rows, history or events. Report a growing path that reaches this gate with no stated bound as a missing budget; do not measure it into one. |
| `alaa-observability-reviewer` | Async jobs, queues, retries, external service calls, failure and degraded paths, production critical flows or new operational states. |
| `alaa-release-guardian` | CI/CD, Docker or container, package, lock or version, configuration and environment, feature flags, deployment order, health checks, startup and shutdown, release notes or rollback changes. |
| `alaa-adversarial-reviewer` | Only when the change is irreversible or has high blast radius (production data movement, auth or tenancy boundaries, a public contract break, deployment topology), or when the selected correctness reviewer `alaa-reviewer` and a specialist return conflicting verdicts that repository evidence does not settle. |

Where two gates overlap, each keeps its own question:

- The API contract reviewer judges whether the transition is safe for existing consumers; the architecture critic judges whether the design is sound.
- The dependency auditor asks whether a dependency is safe to depend on; the release guardian asks whether the change deploys and operates cleanly.
- The accessibility reviewer judges use without a mouse or sight; browser QA gathers functional evidence that a flow works.

The adversarial reviewer runs after the reviewer and any specialist gates, against the same complete change. Its output is a report to the user, not another fix cycle, because a fresh adversarial pass always finds something. A substantive Ent review finding that contradicts correctness approval on the same candidate is a conflicting specialist judgment when repository evidence cannot settle it. A blocked or incomplete Ent status alone is not.

## Failure routing

- Test failures, including clear single-owner failures: collect and route one combined batch through `verification-and-gates.md` Who fixes; never return each failure immediately to its original lane.
- Ambiguous, cross-lane, flaky, timeout, environment, or contamination failure: `alaa-failure-analyst` first.
- For every implementation fix, including security, migration, architecture and contract-compatibility blockers, select the repair role for the remaining work: the Ent specialist route for Ent-owned repairs, Implementation routing for the rest. Preserve the finding verbatim.
- Browser-only reproducible defect: browser QA provides evidence; the owning implementer fixes.
- Test infrastructure defects keep their explicit infrastructure scope inside the serialized repair batch; the verifier never fixes. Environment actions require their existing authority.
