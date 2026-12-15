# Changelog

## 8.4.0 - 2026-12-15

- No equivalent here for the Codex pack's 8.4.0. That change follows the release of `gpt-6.3-astra`: a new exceptional model, `gpt-6.2-astra` moved to history, and source dates. The Claude model set is unchanged: the models overview of 2026-12-15 lists no model newer than Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.2, and Claude Code still defaults each of them to `medium`. The fit table, the dispatch controls and every agent definition of this pack are unchanged; the version follows the pair.
- `alaa-prompting-guide references/41-claude-code-runtime-features.md` corrected seven Claude Code statements on 2026-12-15: the effort of a subagent with no effort control, the advisor exit cases, the model of `Explore`, the concurrent-subagent default, the effort that `/effort ultracode` leaves in place, and the permission mode of workflow subagents. This pack restates none of them, so no rule here changed. `SKILL.md` *Dispatch controls* already requires `model` and `effort` on every dispatch, which removes each inherited case.

## 8.3.1 - 2026-12-15

- Laravel lane binding: the conditional load for a RabbitMQ queue job names two driver skills, `/alaa-laravel-job-rabbitmq` and `/alaa-laravel-rabbitmq-ext-amqp`, and the lane loads the one that owns the RabbitMQ driver package the repository requires. Reason: the pack gained `alaa-laravel-rabbitmq-ext-amqp` for `iamfarhad/laravel-rabbitmq` on 2026-12-15, and the two drivers share no config key semantics. Changed files: `assets/profile-wrappers.json`, the rendered `alaa-implementer-laravel` definition and `assets/manifest.json`. An installed copy of that definition keeps the old binding until it is installed again. The Codex pack carries the same sentence in its 8.3.1.

## 8.3.0 - 2026-11-18

- No equivalent here for the Codex pack's 8.3.0. That change follows the GPT-6.2 model generation and the refreshed OpenAI selector: new Codex model IDs, the *Bounded local decisions* row on Terra, the `high` start of a research lane that verifies facts, and the ban on a lane at `ultra`. The Claude model set and its official effort guidance did not change, and this runtime has no `ultra` effort. The fit table, the dispatch controls and every agent definition of this pack are unchanged; the version moves so that the pair stays aligned.

## 8.2.0 - 2026-11-17

- Pointers that fire at an action, owner direction of 2026-11-17: a reference rule stays in its reference, and the pointer must make the lead open it when it is needed. Evidence: in one orchestrated session the lead opened no orchestrator reference; in 13 lead sessions of the week, `references/verification-and-gates.md` was opened before the first review dispatch in 4 of 10, and `alaa-workflow references/review-mode.md`, two hops from the body, in none (`artifacts/review-loop-analysis-20261117/report.md`). `SKILL.md` *Direct references* now names the section for each action, sends finding triage to its owner in one hop, and tells the lead not to act when the section cannot load. The *Dispatch discipline* line on verification points at that table. No rule moved into the body. `scripts/check_agent_contracts.py` pins the new line.
- Lane-reported deviation: `references/verification-and-gates.md` *Stage B* treats a dispatch instruction or an acceptance criterion that a lane reports as changed or not met as a finding, triaged before the lane is accepted. In the analysed session two lanes reported such deviations, the lead accepted both lanes, and each returned later as a late repair round.
- Workflow scripts, owner decision of 2026-11-17. `SKILL.md` *Dispatch discipline*: an `agent()` call in a Workflow script is a dispatch under this skill, with `model` and `effort` from the *Dispatch controls* table, and the same references govern what the script reviews, verifies and repairs. In the analysed session 311 workflow agents ran with no model option on the session's model.

## 8.1.0 - 2026-11-17

- Dispatch controls in the body, from session evidence of 2026-11-17: 209 of 557 dispatches in two days carried no model and 400 carried no effort, and a lead reported that it never read the allocation rule in `references/routing-matrix.md`. `SKILL.md` *Dispatch controls* now holds the short form of the fit table: one model and one ordinary effort for each row. `scripts/check_agent_contracts.py` `dispatch_controls_failures` fails when the short form and the fit table disagree. The fit table still governs.
- Control mismatch line, owner decision of 2026-11-17. A lane that sees, on runtime evidence, a pair other than the dispatched one, outside the three block causes, writes `CONTROL MISMATCH: requested <pair>, observed <pair>` after its first line and continues. `references/agent-catalog.md` *Return header* states the lead's action. A normal return still carries no model or effort line.
- Incidental file, owner decision of 2026-11-17. `references/routing-matrix.md` *Stack-bound roles*: a file of another family is incidental when no acceptance criterion of the lane is about it and the lane's own change forces its change.
- `references/routing-matrix.md`: the exceptional-model admission names "the strongest non-exceptional model of the table at `high` effort or above" where it said "the high-effort workhorse". The catalog row that defined that term was retired in 8.0.0; step 4 of the same section already sets this bar.

## 8.0.0 - 2026-11-17

- Lane returns carry exceptions only, owner direction of 2026-11-17. No definition asks for an agent, configured, requested or observed model and effort line, and the implementation contract drops its loaded-skills item. The lead reports each lane's model and effort from its own dispatch record (`SKILL.md` *Final report*, `references/model-effort-policy.md`). A lane still blocks when an observable control is inherited-only or unsupported, or when a stale pin or override cannot realize the pair, and an implementer names a required skill it did not load. `scripts/check_agent_contracts.py` `agent_failures` drops the six header literals and now rejects the retired header.
- One read-only sentence per read-only role. It replaces the `Runtime:` line and the read-only half of `Effective authority:`. Write-capable roles keep their own authority lists.
- Implementation roles are named for their stack, owner direction of 2026-11-17. The set is `alaa-implementer` (a stack with no bound role, or an inseparable two-family lane; the dispatch names the owning skills), `alaa-implementer-go`, `alaa-implementer-laravel`, `alaa-implementer-frontend`, `alaa-implementer-haproxy` and `alaa-implementer-delivery`. The owned files select the role; the fit table still selects model and effort. `references/routing-matrix.md` *Implementation routing* keeps the mechanical and bounded predicates as fit-row admissions that the lead records in the dispatch, and every fit row runs on the role of its stack. A plan that names a retired identity maps to the role of its owned files.
- Retired, moved to `_to_delete/20261117-agents-by-stack/`: `alaa-implementer-haiku`, `alaa-implementer-haiku-high`, `alaa-implementer-sonnet-high`, `alaa-implementer-opus`, `alaa-implementer-opus-high`, `alaa-implementer-fable`, `alaa-implementer-infra` and `alaa-planner-high`. Each had the body of a role that stays, and a role name selects no pair. An installer removes no file: move the installed copy of each retired role out of the agent discovery directory in the same update.
- `assets/implementation-contract.md`: the all-stack `Engineering baseline` is removed. A role names only its own stack's skills in its binding, preloads the owning skills of that stack, and loads the skills that the dispatch names for an incidental file. `Profile:` becomes `Admission:` and no longer sends the lane to the routing matrix. `Design method` shrinks to one paragraph. The pruned rules are listed in `artifacts/agent-roles-by-stack-20261117/pruned-rules.md`.
- `alaa-prompting-guide/scripts/profile_projection.py` inserts a stack binding before the contract's `Skills:` paragraph, and the managed planner set is `alaa-planner` alone.
- After the independent instruction review of 2026-11-17: the implementation contract states three rules for every lane that the retired infrastructure binding carried (change a generated file only through its owner source; prove an infrastructure change with the supplied render, diff, lint or dry-run commands and never apply it; follow repository conventions for a file that no binding and no dispatch call covers). A blocked lane names the control it blocks on. The reviewer loads the contract and trust skills when the diff changes a route, a shape, an envelope, a header, a message, a key, a telemetry name or an access check. A resumed plan maps a retired planner or reviewer identity to the role that stays.
- Specialist definitions rewritten and pruned; each removed or merged rule is a ledger row in `artifacts/agent-roles-by-stack-20261117/`. Six roles no longer preload a stack-specific skill: `alaa-reviewer`, `alaa-architecture-critic`, `alaa-performance-profiler`, `alaa-release-guardian`, `alaa-test-strategist` and `alaa-api-contract-reviewer` load a stack-specific skill by a stated condition, and `alaa-implementer-frontend` loads the contract and trust skills by condition.

## 7.1.0 - 2026-11-17

- Allocation by fit, owner direction of 2026-11-17. `references/routing-matrix.md` *All-role task allocation* step 3 changes from "Select the cheapest suitable pair" to "Select the pair that fits". The lead records two facts for each lane, the judgment left to the lane and its search and length, and reads the model and the effort from a fit table that names the supporting row of `alaa-prompting-guide references/90-model-selection.md`. A pair that is too strong and a pair that is too weak are stated as defects of equal weight. The table carries the effort rule within a model and the evidence gate for an exceptional model as one row. A new step 4 adjusts the pair of the remaining work when a lane returns light, incomplete or trivially finished, which *Batch allocation* and *Reassignment* now list as a reassessment point; completed work is not replayed. The allocation record is one line: the role, the pair, and the row and column that selected it. *Implementation routing* names the fit row of each route, and the stack-bound rule records the two fit facts instead of a workload class. The cells are Haiku 5.5, Sonnet 5.5, Opus 5.5 and, as the exceptional model, Fable 5.2, at `low` to `xhigh`.
- `scripts/check_agent_contracts.py` `BOUNDED_REQUIREMENTS`: the literal for the cheapest-pair sentence is reworded with its sentence. No other literal changed and no checker logic changed.
- `references/delegation-prompts.md`: the `<task_controls>` read-back states its reason, that a lane inherits the lead's own value for an omitted control, and `<task_controls>` carries the two fit facts and the fit-table row and column. `references/model-effort-policy.md` already stated the fall-through to the session's value.
- Output rule in every agent definition. All 33 definitions carry one `Output rule:` paragraph after `Effective authority:`: bound the output of each command the agent chooses, run a supplied command unchanged and redirect its output only to a permitted artifact file, read a whole file or diff only when the task needs all of it, return no transcript, full diff or raw log, and keep the return to about 40 lines unless required items need more. The 20 hand-written definitions gained it, and `assets/implementation-contract.md` and `assets/planner-contract.md` carry it for the 13 generated ones in place of their two older return sentences. `SKILL.md` *Dispatch discipline* now names `/alaa-low-noise` in a dispatch only for a discovery-heavy or log-heavy lane.
- Write lanes own their Beads leaf. `references/delegation-prompts.md` `<beads_identity>`: a dispatched write lane gets its own actor and the action `claim`, claims its leaf, reads it back, appends a checkpoint when its position changes and before it returns or stops, and records knowledge as tagged comments. The lead closes the leaf after it reconciles the lane's diff and keeps one `Lane:` line for each live leaf in the root's checkpoint block. `assets/implementation-contract.md` and `alaa-documenter` state the claim, checkpoint and knowledge-comment commands and the checkpoint block, because a lane loads no workflow reference. `alaa-workflow references/task-tracking.md` stays the owner.
- `references/verification-and-gates.md` *Review boundary and execution cadence*: a native plan may have no phase milestone, and `Final phase` then names the root.
- The lead's advisor consultation points. `references/model-effort-policy.md` *Native Advisor consultation*: when the lead's session has an advisor, the lead consults it before it ratifies the plan and before the final report. Consultation changes no pair, authority or gate, and the run never depends on it. `references/delegation-prompts.md`: every dispatch does the four things that `alaa-prompting-guide references/41-claude-code-runtime-features.md` *Prompts for a session that may have an advisor* requires. The envelope carries the goal, constraints and acceptance. Unless the dispatch already states them, `<constraints>` gains the visible-decision line and the save-before-done line. A dispatch has no advisor timing or weight text.
- After the independent review of 2026-11-17: duration selects the effort only, never the model; an explicit user choice still departs from the fit table; the table gains a tie rule between its first rows, a rule for roles that implement nothing, a named ordinary level for each row and a last column that needs a recorded measured gain; a role with no `Task tracking:` block in its definition gets the Beads action `none`.

## 7.0.0 - 2026-11-17

- Second-pass rewrite and rule pruning of contract assets, agent definitions, `SKILL.md` and references under the owner decision of 2026-11-17. Pruned rules are listed in `artifacts/core-skills-compression-20261116/`.

## 6.0.4 - 2026-11-15

- Every `skills:` entry in every managed role is now the plain registered name: 79 entries in the role files and 40 in `assets/profile-wrappers.json`, after the routing entry in 6.0.1. Owner direction, 2026-11-15: use the correct form for all. Each listed skill's body now loads at the start of every run of its role; the summed `SKILL.md` size per role ran from about 3 KB to about 88 KB when measured that day. `scripts/check_agent_grants.py` rejects an entry with a leading slash.
- The four stack bindings return to the wording that states their skills are preloaded, and the implementation contract, `alaa-verifier` and `alaa-architecture-critic` tell the role to apply a preloaded skill instead of loading it, so a lane does not load a skill twice.

## 6.0.3 - 2026-11-15

- Every role that holds CodeGraph and lists its tools, 14 roles, now also lists the built-in `LSP` tool. A live probe on 2026-11-15 showed `alaa-explorer` without it, so the routing skill's exact-semantics row was unreachable for those roles. `scripts/check_agent_grants.py` derives the expected native set from the CodeGraph grant.
- Removed the six `mcp__serena__*` names from `alaa-reviewer`, `alaa-adversarial-reviewer`, `alaa-security-reviewer` and `alaa-failure-analyst`. Serena 2.1.0 runs the REPL interface here and exposes none of them, so the grant gave nothing. Roles without CodeGraph keep no language-service tool.

## 6.0.2 - 2026-11-15

- Pair-drift repair. Owner direction, 2026-11-15: both orchestrator packs state the same behavioural rules, and each difference takes the stronger side. The finding ids below come from the 2026-11-15 orchestrator pair drift audit in the repository's `outputs` directory.
- D01: the four stack bindings in `assets/profile-wrappers.json` tell the lane to load its stack skills before the first edit. They no longer claim a preload, because a `/name` entry preloads nothing. `alaa-verifier` and `alaa-instruction-reviewer` hold no `Skill` tool, so their one `skills:` entry is now the plain name and preloads. `references/agent-catalog.md` *How a lane gets its skills* claims a preload only for a plain-name entry. `scripts/check_agent_grants.py` accepts the plain entry in its reach test for a role without `Skill`.
- D05: the implementation contract adds "After editing, inspect the full diff and callers."
- D07: `SKILL.md` section 0 adds the comparison of installed files with `assets/manifest.json` and the retirement of the installed file of a renamed or removed role.
- D08 to D12: `alaa-adversarial-reviewer`, `alaa-spec-analyst`, `alaa-dependency-auditor`, `alaa-api-contract-reviewer` and `alaa-accessibility-reviewer` each hold the union of both packs' rules in one body. The accessibility RTL check applies where the product ships an RTL locale.
- D13: `alaa-architecture-critic` loads five named domain skills when the change touches their surface.
- D16: `references/routing-matrix.md` no longer cites a bug branch, which this pack does not have.
- D17, D20: the exceptional-admission passage in the implementation contract and the deep-review sentences in `SKILL.md` section 4 hold the union of both packs and are identical in both.
- D22: `SKILL.md` section 7 schedules `scripts/check_agent_grants.py` after any change to `agents/`.
- D25: `alaa-security-reviewer` names `/alaa-trust-gateway-auth` with its slash.
- Codex-only repairs, no change here: D02, D03, D04, D06, D14, D15, D18, D21, D23, D24. This pack expresses D06 by withholding `Agent` from every role. D19 stays a mechanics difference.

## 6.0.1 - 2026-11-15

- Every managed role that listed the routing skill, 31 of 33, now preloads it: its `skills:` entry is the plain name `alaa-code-intelligence-routing`. One week of transcripts showed the routing body in 2 of 982 subagent contexts, and a headless probe (Claude Code 2.1.307) showed that a `/name` entry preloads nothing while a plain name preloads the body with its base directory. `scripts/check_agent_grants.py` requires the plain form.
- Not changed: every other `skills:` entry keeps its leading `/` and stays inert. Converting one adds that skill's whole `SKILL.md` to each run of the role, so it waits for an owner decision; `references/agent-catalog.md` *How a lane gets its skills* records the rule.

## 6.0.0 - 2026-11-14

- Owner direction, 2026-11-14: "I expect the agent to decide and act like a senior developer." The lead makes one verification decision per task at plan time and needs a stated reason for an independent observer. `references/verification-and-gates.md` owns the decision, six floors with reasons, evidence, after-a-fix and who-fixes; `alaa-workflow references/review-mode.md` owns consequence-based triage.
- Removed: "Model capability never waives an observer or mandatory gate"; "implementer evidence never replaces independent acceptance" (kept on floor surfaces); "The analyst diagnoses and never fixes"; "Your results never discharge independent acceptance"; the lead's mechanical-edit-only limit, "run heavy verification" and "permit self-approval"; the `lean`/`standard`/`hardened` profiles; the mandatory Stage C verifier and Stage D reviewer; Gate economics; Maximum cycles and its cycle-count stop.

## 5.9.1 - 2026-11-14

- `alaa-workflow references/workspace-and-integration.md` `## Lane branches and commits`: the lead commits work that a lane returned uncommitted, by path, on the lane branch, and it does not switch the checkout's branch while a writer it does not control is active there; it records isolation instead.
- `references/routing-matrix.md`: a session started before a role was installed may not have it, because a running session received the new roles without a restart.

## 5.9.0 - 2026-11-14

- Owner decision, 2026-11-14: implementation lanes and the documenter commit on a lane branch. The lead creates one lane branch per ready set in its own checkout; lanes whose owned files do not overlap share that checkout and branch, and a worktree stays the route for overlapping files or plan-required isolation. A dispatch grants commit authority by naming the lane branch in the new `<commit>` field; a lane then commits only its owned paths, by path, and never changes what the shared checkout points at. The lead merges an accepted lane branch with `git merge --no-ff` and deletes it: once after the final review under a final boundary, at each phase's review under a phase boundary. `alaa-workflow references/workspace-and-integration.md` `## Lane branches and commits` owns the rule; the implementation contract, the documenter, the gate policy, `SKILL.md` and the implementation, fix-cycle and documenter templates point to it. It replaces the rule that lanes never commit and the parent serializes every commit. Session evidence: 145 of 209 implementation lanes in one week ran `git commit`.
- Owner decision, 2026-11-14: the dispatch carries the admission predicates. The lead records the predicates it verified in `<task_controls>`; the implementation template states what each route records, and `references/routing-matrix.md` *Implementation routing* states the copy. The lane checks the recorded predicates and reads the routing matrix only when none are recorded or one does not hold. Session evidence: implementation lanes spent a median of 26 to 32 tool calls before the first edit.
- The implementation output contract gains a `Skills` item and a `Commits` item. Session evidence: lanes told to load a skill did not load it, and a stack-bound role loaded its owner skills after its edits.
- `scripts/check_agent_contracts.py` requires the new commit protocol and implementer sentences in place of the retired no-commit literals.

## 5.8.0 - 2026-11-14

- Task controls are checked where the lead composes a dispatch: `references/delegation-prompts.md` requires a read-back that the invocation carries a model and an effort parameter that realize the pair in `<task_controls>`, and `references/delegation-prompts/30-implementation.md` names the Agent `model` and `effort` parameters. `references/model-effort-policy.md` states that an omitted parameter falls through the runtime precedence that `alaa-prompting-guide references/41-claude-code-runtime-features.md` owns, which usually ends at the session's model and effort. Session evidence: model omitted in 508 of 714 Agent dispatches, effort in 591. The official workflows page names no effort option for `agent()`, so no Workflow effort rule was added.
- `SKILL.md` *Dispatch discipline* counts live lanes against the runtime's concurrency limit before each spawn or follow-up, frees a slot instead of resending a call after a limit error, and re-dispatches only the remaining scope after a usage-limit error. `alaa-prompting-guide references/41-claude-code-runtime-features.md` owns the limit values, the error text and Workflow-run limits.
- The seven generic implementer profiles preload `/alaa-testing-strategy`, and `references/agent-catalog.md` *How a lane gets its skills* says every implementation role preloads it. Session evidence: 74 lanes were told to use it and never loaded it.

## 5.7.0 - 2026-11-14

- Four stack-bound implementation roles: `alaa-implementer-laravel`, `alaa-implementer-frontend`, `alaa-implementer-go` and `alaa-implementer-infra`. Each one preloads the owning skills of its stack and the testing doctrine through `skills:`, plus the reads its surfaces trigger. `references/routing-matrix.md` *Stack-bound roles* admits them for a single-stack lane outside the mechanical and bounded branches. For such a lane they replace the generic workhorse identities. A session that does not have the role records and dispatches the generic role instead. They select neither model nor effort. Both model policies register them.
- `assets/profile-wrappers.json` accepts an optional `binding` paragraph on an implementation entry. The renderer inserts it before the contract's `Engineering baseline:` line; an entry without it renders unchanged.
- The implementation contract gains an infrastructure line in the engineering baseline and a rule to list every derived contract artifact a public-surface change left stale under boundary conflicts. Every implementer wrapper changes with it.
- The implementation dispatch template scopes the lane's covering test files, writes each resolved skill binding as a call, names the stack-bound role as the registered variant of a single-stack lane, and carries a `<baseline_failures>` field.

## 5.6.0 - 2026-11-14

- Wording rewritten for clarity, with behaviour unchanged: `SKILL.md`, the routing matrix, the model-effort policy, the gate policy, the agent catalog, the implementation template and the implementation and planner contracts now state each rule as complete sentences or numbered steps. `SKILL.md` section 7 states the render, validation and contract checks and their exit codes once, and `references/model-effort-policy.md` points to it.
- Every managed role returns a fixed first line: a gate writes `VERDICT: <token>`, every other role writes `STATUS: COMPLETE`, `STATUS: INCOMPLETE` or `STATUS: BLOCKED`. `references/agent-catalog.md` *Return header* owns the lead's routing. Architecture, security, migration, observability, release, browser QA and performance gates move from role-specific labels to the `VERDICT:` line; the performance gate gains the tokens `WITHIN-BUDGET`, `OVER-BUDGET` and `INCONCLUSIVE`.
- Every role states its completion condition, returns `STATUS: BLOCKED` with the missing inputs instead of a partial judgment, and lists unassessed scope under `NOT ASSESSED`.
- Task controls: a control the subagent cannot observe is recorded as unknown and the lane continues; only an observed missing, inherited-only, unsupported or contradicted control blocks the lane.
- A lane starts no subagent of its own. The implementation contract states it, and the lead owns every dispatch and its allocation.
- The exceptional-model implementer identities state their admission condition in the description.
- The final report is written for a reader who saw no tool call.
- The contract, release, interface, adversarial and spec-analyst dispatch templates defer to the role's native output contract instead of restating it.
- Implementer profiles deny `Agent`, because Claude Code enables subagent nesting by default (verified 2026-11-14). The grants checker requires it.
- The Agent invocation accepts a family alias only; `references/model-effort-policy.md` records passing `opus` for the `claude-opus-5-5` default. A configured advisor reaches subagents, and a Fable 5.2 executor accepts only a Fable 5.2 advisor.

- Task tracking follows the Beads-first policy owned by `alaa-workflow references/task-tracking.md`: Beads when available, plan-held local tasks when not, never a replacement Beads database.
- Remove the `--self-test` modes and the red-fixture corpora from the checkers and renderer; the normal-mode checkers are the validation gate.
- Remove the PowerShell helpers; the pack runs on WSL Linux with Bash and python3.

## 5.5.0 - 2026-10-25

- Start a dependent lane as soon as the lanes it consumes finish; join lanes behind a barrier only when the next step consumes all their outputs.

## 5.4.0 - 2026-10-24

- Draw the fewest lanes that keep write scopes disjoint; the lane, not the subtask, is the dispatch unit, and the lead may make a mechanical local edit.
- Require each acceptance criterion to name its proving check, and carry established anchors in dispatch context.
- Report verification failures per case with stage, first causal error and blocked dependents; zero selected cases never pass.
- Continue the original implementer for the batch repair when its context is valid, then rerun the whole recorded check list.
- Route a recurring harness or environment failure to a bounded reproduction instead of another full run.

## 5.3.0 - 2026-10-09

- Coalesce logical phase outcomes; preserve independent verification, review and triggered gates.
- Route tiny edits before role inspection; consume workflow checkout, curation and dependency records.
- Schedule ready independent lanes against observed host capacity and resource ceilings; remove the fixed writer cap.
- Add medium/high bounded Haiku branches while preserving mechanical no-semantic-discretion admission and Fable inadequacy/explicit-only selection.
- Project canonical bounded implementation profiles and revised workload admissions. Source consistency does not prove calibration or installed activation.


## 5.2.0 - 2026-10-08

- Allow direct automatic mechanical implementation only with exact transformation/exclusions, finite enumerated existing-file scope, expected result, settled design and cheap discriminating checks; file count alone does not decide.
- Preserve workhorse/exceptional routes, normal implementation authority and independent gates; stop and reclassify remaining work if mechanical fit ceases.


## 5.1.0 - 2026-10-08

- Select implementation profiles directly from a grounded plan, with real medium/high workhorse and read-only planner variants.
- Exceptional implementation requires applicable high-workhorse inadequacy or explicit user selection; no speculative complexity promotion or trial ladder.
- Render implementation/planner variants from shared contracts and canonical pins; preserve reviewer generation and consolidated independent gates.

## 5.0.0 - 2026-10-08

- Project the prompting guide's Haiku 5.5, Sonnet 5.5, Opus 5.5 and Fable 5.1 routing; keep calibration unrun and preserve grants. Haiku work has bounded evidence and completion contracts.
- Preserve `alaa-implementer-opus` for admitted unresolved design and add `alaa-implementer-fable` for exceptional long-horizon coupled judgment or diagnosed Opus higher-effort quality gaps. Settled work uses the default implementer; one admitted writer per lane. Installed updates require explicit authority; Opus is not retired.
- Consolidate actual aggregate/child coverage and eligible independent evidence in one check list; preserve mandatory gates and changed-input reruns.

## 4.2.1 - 2026-10-05

- Require decision-specific evidence for difficult implementation; sensitive surfaces and instruction edits with settled designs remain default work.
- Reassess remaining work at assignment, material-change, and fix-cycle boundaries. Preserve evidence and gates during serialized writer handoffs; pipeline-profile escalation remains separate.
- Remove sensitivity-only failure escalation and align role descriptions and dispatch evidence with the routing owner. Preserve role identifiers, model/effort pins, and grants.

## 4.2.0 - 2026-10-02

- Phase A adds an existing-infrastructure check: before the plan approves a lane that creates a container image, toolchain, chart, CI include or template, generator, hook pack, or a script meant for reuse by more than one repository or pipeline, the lead asks `/alaa-memory-os` whether existing infrastructure already provides it, verifies each hit in the owning repository, records `found` or `none` with evidence in the plan, and carries that answer in the lane's dispatch. A run had designed a tools image that an existing CI job image already provided, because no step asked.
- `alaa-researcher`, `alaa-explorer`, and `alaa-architecture-critic` hold the read-only Hindsight set (page search, page read, page list, reflect) and no write tool; `alaa-implementer` and `alaa-implementer-opus` deny the whole `mcp__hindsight` server so they cannot inherit its write tools. The grant checker enforces both. Installed agents receive it only after an authorized reinstall.

## 4.1.0 - 2026-09-25

- Project exact Claude model and effort pins from the prompting guide policy; retain existing role identifiers, bodies and grants.
- Validate pins through the canonical policy CLI; remove local model selection and effort ceilings. Missing policy or unreadable input cannot pass.
- Reject native grant and authority metadata drift as well as MCP drift. These are source checks, not proof of runtime activation or enforcement.

## 4.0.0 - 2026-09-25

- Require explicit installation and commit authority; activation only inspects availability. Integration applies only when requested and authorized; local-only work has no merge prompt.
- Add instruction-contract review and agent-evaluation design duties; preserve independent gates.
- Verdict/status or outcome now comes before configured/requested and observed metadata. Unobservable identity is unknown; consumers must stop expecting an identity assertion on line one.
- Inspect effective sandbox and tool grants instead of claiming enforcement from role metadata.
- Preserve existing executable pins; standard and deep review share the existing reviewer.

## 3.6.0

- The final report now states four completion-lifecycle states independently — `IMPLEMENTED`, `MERGE_CANDIDATE`, `RELEASE_CANDIDATE`, `PUBLISHED` — each with its own verdict, in place of the single final-verdict line. One verdict left a run that was committed and reviewed indistinguishable from one that was merely written, and it let a blocker at the release end erase proof already earned at the implementation end. `alaa-workflow references/workspace-and-integration.md` owns what earns each state, that a later state's blocker never unproves an earlier one, and that a release is requested rather than inferred from an implementation request; this skill names the four states and defines none of them.
- Added a repository checker that fails when a lifecycle state is defined outside its owner or is missing from either orchestrator's final report, so the two reports cannot drift apart or grow a second copy of the definitions.

## 3.5.1

- The bootstrap replaces a differing agent file outright and keeps no backup. It previously copied any differing same-named version into `~/.claude/agents/.alaa-cc-orchestrator-backups/<timestamp>/` first, which left an unmanaged second copy of a definition that is already under version control — and left it inside the directory the runtime scans for agents. Auto-install authority now covers this pack's agent files and its sentinel, and nothing else.

## 3.5.0

- Phase A is now a planning phase rather than an evidence phase, and it never skips. It sets up the workspace, chooses the solution and names the alternatives it rejected, decides the data representation and the complexity bound where either exists, then writes the plan through `/alaa-workflow` as one checklist with a box per subtask. A decomposition written before the solution is chosen decomposes the wrong solution, and every lane afterwards inherits that mistake.
- Added execution profiles. `lean`, `standard`, and `hardened` size the pipeline to the finished plan, so a bounded one-lane change no longer pays the full dispatch cost. `lean` drops the reviewer dispatch, never the review: the lead did not write the diff, so it remains an independent authority over it. Escalation is one-way, and `references/verification-and-gates.md` carries the profile-to-gate mapping.
- Verification is now tiered by what changed. Lanes run the focused tier only, the verifier runs the affected tier once per phase, and the exhaustive tier — full suite, race, end-to-end, highest proof levels — runs exactly once, on the final candidate, after documentation lands. A result stays citable while the tree, the tool versions, the environment, and the flags are unchanged; `/alaa-testing-strategy` owns the tiers and the four validity conditions. The previous shape let several agents re-run the same heavy suites against an unchanged tree, which cost the most and proved the least.
- A failure is classified before it is repaired. `references/failure-taxonomy.md` gained host-environment sub-classes — shell parsing, container runtime, permission and lock, absent executable, stale cache — each with its discriminator, so a product edit is never made against an environment block.
- Replaced "never commit unless requested" with a commit protocol. Each run works on its own branch off a recorded base, refuses to start on a tree dirty with someone else's changes, commits at every completed subtask, and merges into the base only after the user confirms. New Phase F owns that handshake, including base-into-branch conflict resolution, the re-run the merged tree requires, and worktree removal. `alaa-workflow references/workspace-and-integration.md` owns the rules.
- Documentation now carries a size grade. The documenter reaches green, accepts yellow or orange only for the stated reasons, and never leaves a red document behind; `alaa-repo-docs references/15-document-size-and-clustering.md` owns the thresholds.
- Every dispatch now carries a return contract with a line bound, and bulky output goes to the artifact directory as a path rather than into the conversation. An unbounded child return is the most common way a lead's context is flooded, and that cost is charged on every remaining turn.
- Repaired the agent grant gate, which had been failing since 3.4.1 on every allowlisted role, by correcting the rule rather than the roles. The rule required each allowlisted role to drop the `Skill` tool and rely on its preload list alone. Applying it removes runtime skill invocation from every specialist on the theory that the preload list is complete, and nothing in this pack establishes that: a specialist that meets an ecosystem its definition did not anticipate then has no way to load the skill that governs it. The roles keep `Skill`.
- Stopped denying `Skill` to the implementation roles for the same reason, and because it narrowed nothing on a role that already inherits `Bash`, `Read`, `Write`, and `Edit` while making the dispatch's own `clean_code_skill` field unsatisfiable. The safety deny set is now exactly Serena's shell tool, a real second path to the shell that bypasses the runtime's approval rules.
- Replaced the removed rule with reachability, checked in both directions: every name in a `skills:` preload list must resolve to an installed skill, since a stale preload removes a standard silently; and a role that does not hold `Skill` must preload every installed skill its body names, since it has no other way to reach one. `alaa-verifier` is the only such role, and removing its preload was observed to fail the gate. Resolution is reported as skipped, never as passed, when no skill root is visible.
- Preloaded the skills four roles were told to apply but never carried: the constitution for the architecture critic, both runtime performance skills for the profiler, the Go testing skill for the test strategist, and the testing doctrine for the verifier, which could not otherwise name the proof level and tier it is required to report. The self-test grew from five red fixtures to nine and covers the deny set in both directions.
- Scoped plan writing to orchestrator mode. Advisor mode answers a plan, critique, or review request in the reply and creates no branch, commit, or plan file unless the user asks, because a request to think about the work is not authorization to change the tree.
- Stopped the `lean` profile from naming which specialists it excludes. Its exclusion list did not cover every Phase D trigger — a one-lane retry or background-job change qualified as `lean` while still needing the observability reviewer — and any such list is a second copy of the routing matrix that goes stale. The profile now decides how gate 4 is performed and how much ceremony the phases carry; gate 5 stays conditional at every profile, on the triggers `references/routing-matrix.md` owns and nowhere else.
- Moved base integration ahead of the exhaustive tier. The tier ran on the final candidate and the base was merged in afterwards, so a base that advanced conflict-free reached the merge with evidence that described a different tree. Phase E now integrates first and records the base commit it observed, and Phase F reruns only when the base advanced past that commit. `/alaa-testing-strategy` owns the invariant: the exhaustive tier runs on the tree that will land, and a clean integration invalidates it exactly as a conflicted one does, because no conflict means no edit was needed rather than that the combination was observed.
- Replaced six copies of the document size ladder — both skill bodies, both documenter agents, both dispatch templates — with a route to `alaa-repo-docs references/15-document-size-and-clustering.md`. The copies also said never leave a red document behind while the owner permits one with explicit human approval, so the duplicate was already deciding something it does not own. The documentation gate now consumes that skill's measuring command and its exit codes instead of restating its thresholds.
- Added a run-accounting line to the final report: agents dispatched and distinct roles among them, checks run versus cited, and the branch span from the plan's creation to the last commit. Every figure already exists in the roster, the evidence table, or the git reconciliation that step 6 performs anyway, so the accounting adds no command and no bookkeeping — a run that measures its own slowness by being slower has answered nothing. No budget is stated for any of the three, because a threshold invented here would be enforced everywhere and grounded nowhere; they are diagnostic together, and the previous shape left a slow run with no evidence at all about why.
- Restructured both bodies. Phase detail, the intake list, and the cross-phase curation step moved into `references/verification-and-gates.md`, which now owns the pipeline as well as the gates — the phases are the gate order, and the separate ten-item gate list it used to carry was a second ordering of the same pipeline. The body keeps the phase table, the profiles, the report shape, and the authority boundaries. `SKILL.md` went from 223 lines to 163, below the 182 it started this batch at, so the capabilities added here cost less always-loaded context than what preceded them.
- Folded the specialist trigger list out of the body and named each agent in its own `references/routing-matrix.md` section instead, which is where the trigger already lived. Pruned the anti-pattern list from 24 entries to 19 by merging pairs and dropping those that only restated a rule stated above them.
- Routed every specialist condition to `references/routing-matrix.md` and left none behind. The pipeline named the moment and the agent but also restated the trigger, and each restatement was narrower than the owner: security had become "trust-boundary changes" against twelve named conditions, and the dependency auditor had lost replacement, lockfile drift, and transitive shift. A shorter local copy of a trigger list does not read as a summary at dispatch time — it reads as the list, and the conditions it dropped become gates nobody ran. Five further copies were found in the same class and removed with it.
- Stated that every profile runs all six phases. The profile table had implied `lean` skips phases while the text said the six-phase shape was not mandatory, leaving no way to determine which phases `lean` actually runs. A phase skipped is a gate skipped and no profile holds that authority: `lean` removes dispatches, not phases.
- Closed five contract defects a second review found, three of them introduced by the restructure above. The pipeline heading had lost the word that scoped it to orchestrator mode, so Phases A, B, and F read as instructions in advisor mode, where creating a branch and committing are forbidden. Phase C's exit condition read "`PASS` or classified", which let a classified `PRODUCT-FAILURE` satisfy it and Phase D begin on known-failing verification; it now requires `PASS` or a phase that ended blocked with the failure's owner named. And the anti-pattern list still called running the full pipeline under `lean` a defect while the profile section said every profile runs all six phases — `lean` removes dispatches, never phases, and all three statements now say that.
- Reduced the agent catalog's `Trigger` column to a `Subject` column that decides nothing. It was a second, shorter trigger list — security lost sessions, downloads, command construction, serialization, and privileged operations against the matrix's twelve conditions — and a roster line read as a trigger under-fires, because the conditions it leaves out are still conditions.
- Split the adversarial reviewer's two trigger arms, which are not interchangeable. The blast-radius arm is known in Phase A and selects the `hardened` profile; the conflicting-verdict arm is discovered in Phase D and fires the reviewer inside the profile already running. Treating them as one made a Phase D discovery reselect the profile retroactively and demand a Phase A gate the run had already passed.

## 3.4.1

- Removed the routing-owned Laravel Boost hardening rule. Read-only lanes retain exact question-scoped Boost allowlists, while implementation lanes inherit Boost's native surface; this orchestrator no longer denies `tinker` or `record-rule` or claims they must be switched off at the server.
- Repaired the existing 3.4.0 grant drift by removing bare `Skill` from MCP-enabled allowlists and re-enabling the checker rule that rejects unscoped skill access; the named routing skill remains preloaded.

## 3.4.0

- Replaced broad `Skill` access with a preloaded `/alaa-code-intelligence-routing` skill for MCP-enabled roles; inherited implementation roles now explicitly deny bare `Skill` as well.
- Changed the grant checker from generic blacklists to the catalog's exact per-role MCP assignments and exact implementation deny set, with missing, extra, and routing-preload red fixtures.
- Wired the grant checker into pack validation and documented its exact command and exit-code contract in the skill body and catalog.

## 3.3.0

- Every agent file now fixes the code-intelligence servers its role may reach. A role that cannot ask a server's question no longer holds it, and the tool descriptions it never used stop arriving in that role's window on every dispatch. `references/agent-catalog.md` records the assignment; `/alaa-code-intelligence-routing` owns the grant classes behind it.
- Read-only review lanes receive Serena tools by exact name rather than the whole server. An MCP server is a separate process, so a withheld `Edit` tool and a restrictive permission mode never constrained it — a lane declared read-only could still rename or delete a symbol repository-wide. The allow list is the only form of that boundary that holds.
- Removed Serena's shell tool from the implementation lanes. They already hold `Bash` under the runtime's approval rules, and a second path to the shell that bypasses those rules is a hole rather than a capability.
- A lane's grant is now an anti-pattern to widen inside a dispatch. It belongs in the agent file, which is also what a reinstall restores.
- Gave `alaa-documenter` a real tool allow list instead of a deny list. It previously inherited every tool in the session; it now holds exactly what a documentation lane needs.
- Framework-context access is scoped per role in composable classes — documentation and versions, live schema, URL resolution, application errors, browser surfaces — rather than one bundle, so a migration lane holds no browser logs and a browser lane holds no connection inventory. `tinker` and `record-rule` are denied in every lane and switched off at the server.
- Every lane granted a code-intelligence server keeps the ability to invoke the routing skill. A grant without the contract that chooses among the granted servers recreates the problem the grant was meant to solve, and a lane whose allow list omits the skill surface cannot act on the repository binding that tells it to.
- Added `scripts/check_agent_grants.py`. It resolves each definition the way the runtime does and fails on a read-only lane holding a mutating tool, a forbidden framework tool left reachable, a granted lane that cannot reach the routing contract, and an allow list that could refuse to launch. A parse alone never proved any of those.
- Narrowed the cross-runtime sweep exemption in `scripts/validate_pack.py` from the whole "When NOT to use" section to the single negative-routing line, so the section stays covered for anything else placed in it.

## 3.2.0

- Wired three doctrine skills into the roles that were already gated on their subjects but had no standard behind them. `alaa-architecture-critic` now reviews against `/alaa-system-design`, `alaa-test-strategist` applies `/alaa-testing-strategy`, and `alaa-performance-profiler` measures against the complexity budget `/alaa-algorithms-data-structures` owns. Each is loaded through the agent's `skills` list and named in its dispatch template, so the standard arrives with the lane rather than depending on the lead remembering it.
- Phase A now runs a design pass before implementation on three conditions the architecture critic's gate never covered — a change of data owner, a dependency added or removed between components, and a new deployable unit — so the critic reviews a design record with its decisions made instead of a plan that can only be accepted or rejected whole.
- `alaa-verifier` now names the proof level each `PASS` reached. A check run against an embedded substitute and the same check against the real engine are indistinguishable from the command line, and the level is what tells a reader whether the result needs re-running.
- Replaced the test strategist's restatement of layer placement, failure-mode ordering, and the broken-implementation challenge with a pointer to the skill that owns them, so the two cannot drift apart.

## 3.1.1

- Extended the authoring escalation criterion: the wording of these artifacts carries as much judgment as their structure. In a skill the prose is the executable logic — nothing underneath enforces what a sentence failed to say — so drafting the text is the judgment rather than the write-up of it.

## 3.1.0

- Closed a routing gap found in use: the escalation criteria were all software-shaped, so a judgment-dense lane that touched no API, boundary, migration or concurrency surface matched nothing and fell to the default implementer. Authoring or rewriting a skill, prompt, agent definition, instruction file, architecture document, or any standard other agents follow is now a named escalation criterion in its own right. The policy did not change — the criteria list now matches the policy it was always meant to serve.

## 3.0.0

Breaking revision. Re-read `references/model-effort-policy.md` before relying on any prior pin.

- Migrated off Opus 4.8 and Fable 5 entirely. Opus 5 is now the lead and the whole top tier. Opus 4.8 is superseded at identical pricing by a materially more capable model; Opus 5 reaches near-parity with Fable 5 on published coding and agentic benchmarks at substantially lower cost, which removed the argument for a fourth tier.
- Lead calibration inverted for the new flagship, which behaves opposite to Opus 4.8 on three axes. It delegates readily rather than under-spawning, so delegation guidance now caps instead of encouraging. It verifies and self-corrects without prompting, so the "add a final verification step" and "double-check your work" instructions were removed as pure cost. It runs longer and narrates more, so reports and written deliverables now carry explicit length calibration.
- Verification reframed explicitly as an authority boundary rather than redundancy, so the verifier, reviewer and specialist gates survive the removal above and are never skipped on the grounds that a lane already checked itself.
- New effort ladder with an explicit tier ceiling: Sonnet is capped at `high`, and a lane needing more changes model rather than effort. `max` is no longer a legal pin anywhere — it survives only as a named per-invocation retry after a documented failure at `xhigh`.
- Pin corrections: the implementer moved from `xhigh` to `high` under the new ceiling; the explorer rose from `low` to `medium`; the documenter stepped down from `high` to `medium`.
- Added `references/model-effort-policy.md` as the single owner of every model and effort decision, and `references/agent-catalog.md` for parity with the companion pack.
- Six new roles, each conditionally gated: `alaa-implementer-opus` (escalated implementation, now a first-class agent rather than a fragile per-invocation model override), `alaa-spec-analyst`, `alaa-adversarial-reviewer`, `alaa-api-contract-reviewer`, `alaa-dependency-auditor`, `alaa-accessibility-reviewer`. Catalog is now 21 roles.
- Reviewer now reports every finding including uncertain and low-severity ones, leaving ranking to a downstream step, and no longer carries the adversarial lens that `alaa-adversarial-reviewer` now owns.
- Added `scripts/validate_pack.py`: validates every agent's frontmatter, model and effort pin and identity line, enforces the Sonnet ceiling and the no-`max`-pin rule, checks that the skill, routing matrix and catalog agree with the agents on disk, and sweeps the whole pack for cross-runtime leaks.
