# Changelog

## 8.4.0 - 2026-12-15

- GPT-6.3 Astra. OpenAI released `gpt-6.3-astra` on 2026-12-11; no GPT-6.3 Sol, Terra or Luna exists. The exceptional model of the fit table in `references/routing-matrix.md` *All-role task allocation* is now `gpt-6.3-astra`. `gpt-6.2-astra` joins `gpt-6-astra`, `gpt-6.1-sol` and `gpt-6-sol` as history: `alaa-prompting-guide assets/codex-model-policy.json` 4.0.0 disables its selection, and step 2 excludes it. Reason: the newest-member rule of `alaa-prompting-guide references/90-model-selection.md`; the Codex models page calls GPT-6.2 Astra "an earlier Astra model", and the selector and the subagents page no longer name it (all read 2026-12-15). The owner gave no ruling on this retirement; a legacy request under that reference still reaches `gpt-6.2-astra`.
- The Luna, Terra and Sol rows, the short table in `SKILL.md` *Dispatch controls* and the default alias `sol-6.2-medium` are unchanged. GPT-6.2 Sol is still the current Sol, and the official cells that these rows cite did not change in the selector of 2026-12-15.
- Selector of 2026-12-15, 15 changed cells. Four higher-quality cells moved from Sol `xhigh` to Astra `xhigh`: *Update or debug existing software*, *Build application features*, *Research decisions and verify facts* and *Analyze data and solve problems*; the other two cells of that last row moved to Sol. *Design a page or interface* and *Animate a 3D model* name Astra at all three priorities, and *Build interactive 3D experiences* names it at balanced. No rule changed for them. The first arm of the exceptional-model admission now covers a lane whose task is one of these rows at the selected priority, with the record that the arm requires.
- The Astra row says that an official `xhigh` or `max` cell needs a recorded measured gain. Reason: *Animate a 3D model* now has a `max` cell.
- Research lanes: the *Ordinary* cell for one short fact check is marked as local policy. The rationale text that supported it was in the selector asset of 2026-11-18, and the current asset carries no rationale for that row.
- The ban on a lane at `ultra` now cites `alaa-prompting-guide references/12-gpt-6.md` *Delegation and Ultra*. The Codex models and subagents pages state the Ultra behavior for the client, so the ban covers `gpt-6.3-astra` too.
- `scripts/check_agent_contracts.py`: the eligibility literal follows its sentence. No checker logic changed.
- Carry-over review of the agent definitions against `alaa-prompting-guide references/12-gpt-6.md` *GPT-6.3 Astra guidance*: no definition changed. No definition holds a model name or an effort value. The GPT-6.3 guidance is documented for one model, and each definition also runs on Luna, Terra and Sol; the lead applies it in the dispatch of a GPT-6.3 Astra lane through `SKILL.md` *Dispatch discipline*. Installed definitions need no new installation for this change.
- Not verified: no call to `gpt-6.3-astra` ran on this host. The host model catalog, written by client 0.171.0, lists the ID with `low` to `ultra`; the installed CLI is 0.166.0, and no page states a minimum CLI version.

## 8.3.1 - 2026-12-15

- Laravel lane binding: the conditional load for a RabbitMQ queue job names two driver skills, `/alaa-laravel-job-rabbitmq` and `/alaa-laravel-rabbitmq-ext-amqp`, and the lane loads the one that owns the RabbitMQ driver package the repository requires. Reason: the pack gained `alaa-laravel-rabbitmq-ext-amqp` for `iamfarhad/laravel-rabbitmq` on 2026-12-15, and the two drivers share no config key semantics. Changed files: `assets/profile-wrappers.json`, the rendered `alaa-implementer-laravel` definition and `assets/manifest.json`. An installed copy of that definition keeps the old binding until it is installed again. The Claude Code pack carries the same sentence in its 8.3.1.

## 8.3.0 - 2026-11-18

- GPT-6.2 generation, owner direction of 2026-11-18. The active Codex models are `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6.1-terra` and `gpt-6-luna`. `gpt-6-astra` and `gpt-6.1-sol` join `gpt-6-sol` as history: `alaa-prompting-guide assets/codex-model-policy.json` 3.0.0 disables their selection, and `references/routing-matrix.md` step 2 never falls back to a historical model. One `codex exec` call at `low` returned for each new ID on this host before the change. Evidence and sources: `artifacts/gpt-6-2-upgrade-20261118/report.md`.
- Fit table on the official cells, owner decision of 2026-11-18. The served selector changed in its 13 November editorial review. `references/routing-matrix.md` *All-role task allocation*: the Sol rows name `gpt-6.2-sol` and the exceptional model is `gpt-6.2-astra`; the *Bounded local decisions* row names `gpt-6.1-terra` (short `low`, the balanced cell of *Fix a well-scoped bug*; ordinary `medium`, the guide pair for focused fixes that can be verified; long `high`, local policy), with `gpt-6-luna` at the same column only on an explicit user cost priority; a research lane whose return is a decision or a verdict on a disputed fact starts at `high`, the balanced cell of *Research decisions and verify facts*. Every Terra pair needs the bounded-suitability predicates, and a lane in a later fit row never takes one. Every support cell cites the row names of the refreshed `alaa-prompting-guide references/90-model-selection.md`. *Codex Terra eligibility* keeps only what the row does not state. The bounded row costs more than before: the earlier pair was Luna `medium`.
- No lane runs at `ultra`. At `ultra` Codex starts subagents on its own (GPT-6.2 prompting guide, read 2026-11-18), and a lane starts no subagent. `max` still needs a recorded measured gain. `SKILL.md` *Dispatch controls* states the short form.
- `SKILL.md` *Dispatch controls* short table and the default alias in `references/model-effort-policy.md` (`sol-6.2-medium`, `gpt-6.2-sol` at `medium`) follow the fit table. `scripts/check_agent_contracts.py`: `DEFAULT_MODEL_CLAUSES` and the eligibility literal are reworded with their sentences. No checker logic changed.
- Carry-over review of the agent definitions against `alaa-prompting-guide references/12-gpt-6.md` *GPT-6.2 behavior*: no definition changed. The definitions carry no model name, no effort value and no general concision line, and each one also runs on Luna and Terra, for which no source documents the GPT-6.2 behaviors. The lead applies the GPT-6.2 repairs in the dispatch of a GPT-6.2 lane through `SKILL.md` *Dispatch discipline*, which words each dispatch under /alaa-prompting-guide. The ledger is in the report named above.

## 8.2.0 - 2026-11-17

- Pointers that fire at an action, owner direction of 2026-11-17: a reference rule stays in its reference, and the pointer must make the lead open it when it is needed. Evidence: in one orchestrated session the lead opened no orchestrator reference; in 13 lead sessions of the week, `references/verification-and-gates.md` was opened before the first review dispatch in 4 of 10, and `alaa-workflow references/review-mode.md`, two hops from the body, in none (`artifacts/review-loop-analysis-20261117/report.md`). `SKILL.md` *Direct references* now names the section for each action, sends finding triage to its owner in one hop, and tells the lead not to act when the section cannot load. The *Dispatch discipline* line on verification points at that table. No rule moved into the body. `scripts/check_agent_contracts.py` pins the new line.
- Lane-reported deviation: `references/verification-and-gates.md` *Stage B* treats a dispatch instruction or an acceptance criterion that a lane reports as changed or not met as a finding, triaged before the lane is accepted. In the analysed session two lanes reported such deviations, the lead accepted both lanes, and each returned later as a late repair round.
- The Claude pack gained a rule for Workflow scripts in the same change. Codex has no equivalent mechanism, so this pack takes no counterpart.

## 8.1.0 - 2026-11-17

- Dispatch controls in the body, from session evidence of 2026-11-17: 209 of 557 dispatches in two days carried no model and 400 carried no effort, and a lead reported that it never read the allocation rule in `references/routing-matrix.md`. `SKILL.md` *Dispatch controls* now holds the short form of the fit table: one model and one ordinary effort for each row. `scripts/check_agent_contracts.py` `dispatch_controls_failures` fails when the short form and the fit table disagree. The fit table still governs.
- Control mismatch line, owner decision of 2026-11-17. A lane that sees, on runtime evidence, a pair other than the dispatched one, outside the three block causes, writes `CONTROL MISMATCH: requested <pair>, observed <pair>` after its first line and continues. `references/agent-catalog.md` *Return header* states the lead's action. A normal return still carries no model or effort line.
- Incidental file, owner decision of 2026-11-17. `references/routing-matrix.md` *Stack-bound roles*: a file of another family is incidental when no acceptance criterion of the lane is about it and the lane's own change forces its change.
- `references/routing-matrix.md`: the exceptional-model admission names "the strongest non-exceptional model of the table at `high` effort or above" where it said "the high-effort workhorse". The catalog row that defined that term was retired in 8.0.0; step 4 of the same section already sets this bar.
- `scripts/check_agent_grants.py --resolved-agents-dir` accepts the two roles that other skills install into the same directory, `alaa-ent-specialist` and `alaa-rule-writer` (`EXTERNAL_ROLES`). Every other uncatalogued role, a retired one included, still fails. Before this change a correct installation could not exit `0`.

## 8.0.0 - 2026-11-17

- Lane returns carry exceptions only, owner direction of 2026-11-17. No definition asks for an agent, configured, requested or observed model and effort line, and the implementation contract drops its loaded-skills item. The lead reports each lane's model and effort from its own dispatch record (`SKILL.md` *Final report*, `references/model-effort-policy.md`). A lane still blocks when an observable control is inherited-only or unsupported, or when a stale pin or override cannot realize the pair, and an implementer names a required skill it did not load. `scripts/check_agent_contracts.py` `agent_failures` drops the six header literals and now rejects the retired header.
- One read-only sentence per read-only role. It replaces the scattered shell-only clauses, which only five roles carried, and the read-only half of `Effective authority:`. Write-capable roles keep their own authority lists.
- Implementation roles are named for their stack, owner direction of 2026-11-17. The set is `alaa-implementer` (a stack with no bound role, or an inseparable two-family lane; the dispatch names the owning skills), `alaa-implementer-go`, `alaa-implementer-laravel`, `alaa-implementer-frontend`, `alaa-implementer-haproxy` and `alaa-implementer-delivery`. The owned files select the role; the fit table still selects model and effort. `references/routing-matrix.md` *Implementation routing* keeps the mechanical and bounded predicates as fit-row admissions that the lead records in the dispatch, and every fit row runs on the role of its stack. A plan that names a retired identity maps to the role of its owned files.
- Retired, moved to `_to_delete/20261117-agents-by-stack/`: `alaa-implementer-low`, `alaa-implementer-high`, `alaa-implementer-xhigh`, `alaa-implementer-luna`, `alaa-implementer-luna-low`, `alaa-implementer-luna-high`, `alaa-implementer-astra`, `alaa-implementer-astra-medium`, `alaa-implementer-astra-xhigh`, `alaa-implementer-infra`, `alaa-planner-high` and `alaa-reviewer-deep`. Each had the body of a role that stays, and a role name selects no pair. An installer removes no file: move the installed copy of each retired role out of the agent discovery directory in the same update.
- `assets/implementation-contract.md`: the all-stack `Engineering baseline` is removed. A role names only its own stack's skills in its binding, loads them before the first edit, and loads the skills that the dispatch names for an incidental file. `Profile:` becomes `Admission:` and no longer sends the lane to the routing matrix. `Design method` shrinks to one paragraph. The pruned rules are listed in `artifacts/agent-roles-by-stack-20261117/pruned-rules.md`.
- `alaa-prompting-guide/scripts/profile_projection.py` inserts a stack binding before the contract's `Skills:` paragraph, and the managed planner set is `alaa-planner` alone.
- Drift repair against the paired pack's preloads: `alaa-reviewer` loads /alaa-security-review and `alaa-security-reviewer` loads /alaa-services-contract before they judge.
- After the independent instruction review of 2026-11-17: the implementation contract states three rules for every lane that the retired infrastructure binding carried (change a generated file only through its owner source; prove an infrastructure change with the supplied render, diff, lint or dry-run commands and never apply it; follow repository conventions for a file that no binding and no dispatch call covers). A blocked lane names the control it blocks on. The reviewer loads the contract and trust skills when the diff changes a route, a shape, an envelope, a header, a message, a key, a telemetry name or an access check. A resumed plan maps a retired planner or reviewer identity to the role that stays.
- Specialist definitions rewritten and pruned; each removed or merged rule is a ledger row in `artifacts/agent-roles-by-stack-20261117/`. This runtime has no preload, so the paired pack's preload reductions have no equivalent here: the affected roles state the same load conditions in their instructions. `scripts/render_agents.py` renders one reviewer.

## 7.1.0 - 2026-11-17

- Allocation by fit, owner direction of 2026-11-17. `references/routing-matrix.md` *All-role task allocation* step 3 changes from "Select the cheapest suitable pair" to "Select the pair that fits". The lead records two facts for each lane, the judgment left to the lane and its search and length, and reads the model and the effort from a fit table that names the supporting row of `alaa-prompting-guide references/90-model-selection.md`. A pair that is too strong and a pair that is too weak are stated as defects of equal weight. The table carries the effort rule within a model and the evidence gate for an exceptional model as one row. A new step 4 adjusts the pair of the remaining work when a lane returns light, incomplete or trivially finished, which *Batch allocation* and *Reassignment* now list as a reassessment point; completed work is not replayed. The allocation record is one line: the role, the pair, and the row and column that selected it. *Implementation routing* names the fit row of each route, and the stack-bound rule records the two fit facts instead of a workload class. The cells are `gpt-6-luna`, `gpt-6.1-terra` only under *Codex Terra eligibility*, `gpt-6.1-sol` and, as the exceptional model, `gpt-6-astra`, at `low` to `xhigh`. The *Ordinary* cell is the balanced cell of the named official row, or local policy where the row says so; every cell that a row does not call official is marked as local policy, not a vendor row.
- `scripts/check_agent_contracts.py` `BOUNDED_REQUIREMENTS`: the literal for the cheapest-pair sentence is reworded with its sentence. No other literal changed and no checker logic changed.
- `references/delegation-prompts.md`: the `<task_controls>` read-back states its reason, that a lane inherits the lead's own value for an omitted control, and `<task_controls>` carries the two fit facts and the fit-table row and column. `references/model-effort-policy.md` now states that an unset subagent model or effort inherits the parent agent's value (Codex subagents page, read 2026-11-17).
- Output rule in every agent definition. All 37 definitions carry one `Output rule:` paragraph after `Effective authority:`: bound the output of each command the agent chooses, run a supplied command unchanged and redirect its output only to a permitted artifact file, read a whole file or diff only when the task needs all of it, return no transcript, full diff or raw log, and keep the return to about 40 lines unless required items need more. The 19 hand-written definitions gained it, and `assets/reviewer-contract.md`, `assets/implementation-contract.md` and `assets/planner-contract.md` carry it for the 18 generated ones in place of the two older return sentences. `SKILL.md` *Dispatch discipline* now names `/alaa-low-noise` in a dispatch only for a discovery-heavy or log-heavy lane.
- Write lanes own their Beads leaf. `references/delegation-prompts.md` `<beads_identity>`: a dispatched write lane gets its own actor and the action `claim`, claims its leaf, reads it back, appends a checkpoint when its position changes and before it returns or stops, and records knowledge as tagged comments. The lead closes the leaf after it reconciles the lane's diff and keeps one `Lane:` line for each live leaf in the root's checkpoint block. `assets/implementation-contract.md` and `alaa-documenter` state the claim, checkpoint and knowledge-comment commands and the checkpoint block, because a lane loads no workflow reference. `alaa-workflow references/task-tracking.md` stays the owner.
- `references/verification-and-gates.md` *Review boundary and execution cadence*: a native plan may have no phase milestone, and `Final phase` then names the root.
- No equivalent here for the Claude Code pack's two advisor consultation points and its advisor rule for dispatches: this runtime has no native advisor. `references/model-effort-policy.md` and `references/delegation-prompts.md` gain no advisor text.
- The `README-fa.md` version line is `7.1.0`.
- After the independent review of 2026-11-17: duration selects the effort only, never the model; an explicit user choice still departs from the fit table; the table gains a tie rule between its first rows, a rule for roles that implement nothing, a named ordinary level for each row and a last column that needs a recorded measured gain; a role with no `Task tracking:` block in its definition gets the Beads action `none`.

## 7.0.0 - 2026-11-17

- Second-pass rewrite and rule pruning of contract assets, agent definitions, `SKILL.md` and references under the owner decision of 2026-11-17. Pruned rules are listed in `artifacts/core-skills-compression-20261116/`. The `README-fa.md` version line is `7.0.0`.

## 6.0.4 - 2026-11-15

- No Codex change. `alaa-cc-orchestrator` 6.0.4 converts every Claude `skills:` preload entry to the plain name. Codex has no preload, so its role instructions keep the sentence that tells the lane to load each skill.

## 6.0.3 - 2026-11-15

- No Codex change. `alaa-cc-orchestrator` 6.0.3 grants the built-in `LSP` tool to its CodeGraph roles; Codex has no such tool. The Serena read-set names in this pack's role templates are stale under Serena's REPL interface as well; they stay until the owner decides the Serena configuration.

## 6.0.2 - 2026-11-15

- Pair-drift repair. Owner direction, 2026-11-15: both orchestrator packs state the same behavioural rules, and each difference takes the stronger side. The finding ids below come from the 2026-11-15 orchestrator pair drift audit in the repository's `outputs` directory.
- D02, D03, D04: `alaa-documenter`, `alaa-explorer` and `alaa-browser-qa` gain the scope, return-to-lead and completion rules of their Claude counterparts. Browser QA tests the declared scenario and its supplied boundary states, and returns missing decisions to the lead.
- D06: the planner contract, the reviewer contract and 18 hand-written roles add "Start no subagent. The lead owns every dispatch and its task allocation, so return work that needs another lane." `alaa-instruction-reviewer` already forbids delegation and is unchanged.
- D08 to D12: `alaa-adversarial-reviewer`, `alaa-spec-analyst`, `alaa-dependency-auditor`, `alaa-api-contract-reviewer` and `alaa-accessibility-reviewer` each hold the union of both packs' rules in one body. The accessibility RTL check applies where the product ships an RTL locale.
- D13: `alaa-architecture-critic` loads its domain skills only when the change touches their surface, and the list adds /alaa-laravel-architecture.
- D14: `SKILL.md` section 7 covers every agent-instruction change and all three contract assets.
- D15, D18: `references/agent-catalog.md` adds the pre-dispatch skill-reach check and the planner grant row.
- D17, D20: the exceptional-admission passage in the implementation contract and the deep-review sentences in `SKILL.md` section 4 hold the union of both packs and are identical in both.
- D21, D23: `SKILL.md` reports configured and requested settings separately from observed identity, and advisor-mode output recommends agent, model, and effort.
- D24: native Advisor consultation in the Claude pack is a Claude Code mechanic. `alaa-prompting-guide references/11-codex-runtime-features.md` documents no Codex equivalent (read 2026-11-15), so this pack carries no such route.
- Claude-only repairs, no change here: D01, D05, D07, D16, D22, D25. D19 stays a mechanics difference: this pack's instruction reviewer inspects files through shell and Git commands.

## 6.0.1 - 2026-11-15

- Every managed role except `alaa-instruction-reviewer` and `alaa-verifier` now carries one instruction: load /alaa-code-intelligence-routing before the first source search in a CodeGraph-indexed repository and apply its operation card. This is the Codex equivalent of the plain-name `skills:` preload in `alaa-cc-orchestrator` 6.0.1: Codex has no preload, so the role instruction names the skill. One week of Codex sessions showed about 5,800 `exec` calls with shell search or read against about 350 with CodeGraph (coarse count, 2026-11-15).

## 6.0.0 - 2026-11-14

- Owner direction, 2026-11-14: "I expect the agent to decide and act like a senior developer." The lead makes one verification decision per task at plan time and needs a stated reason for an independent observer. `references/verification-and-gates.md` owns the decision, six floors with reasons, evidence, after-a-fix and who-fixes; `alaa-workflow references/review-mode.md` owns consequence-based triage.
- Removed: "Model capability never waives an observer or mandatory gate"; "implementer evidence never replaces independent acceptance" (kept on floor surfaces); "The analyst diagnoses and never fixes"; "Your results never discharge independent acceptance"; the lead's mechanical-edit-only limit, "run heavy verification" and "permit self-approval"; the `lean`/`standard`/`hardened` profiles; the mandatory Stage C verifier and Stage D reviewer; Gate economics; Maximum cycles and its cycle-count stop.

## 5.9.1 - 2026-11-14

- `alaa-workflow references/workspace-and-integration.md` `## Lane branches and commits`: the lead commits work that a lane returned uncommitted, by path, on the lane branch, and it does not switch the checkout's branch while a writer it does not control is active there; it records isolation instead.
- `references/routing-matrix.md`: a session started before a role was installed may not have it, because a running session received the new roles without a restart.
- `references/verification-and-gates.md` states the Codex mechanic: the `workspace-write` sandbox keeps `.git` read-only, so the lead records the lane branch, sets `<commit>` to none and commits each lane's returned work under step 9. `alaa-prompting-guide references/11-codex-runtime-features.md` holds the sandbox fact, verified 14 November 2026.

## 5.9.0 - 2026-11-14

- Owner decision, 2026-11-14: implementation lanes and the documenter commit on a lane branch. The lead creates one lane branch per ready set in its own checkout; lanes whose owned files do not overlap share that checkout and branch, and a worktree stays the route for overlapping files or plan-required isolation. A dispatch grants commit authority by naming the lane branch in the new `<commit>` field; a lane then commits only its owned paths, by path, and never changes what the shared checkout points at. The lead merges an accepted lane branch with `git merge --no-ff` and deletes it: once after the final review under a final boundary, at each phase's review under a phase boundary. `alaa-workflow references/workspace-and-integration.md` `## Lane branches and commits` owns the rule; the implementation contract, the documenter, the gate policy, `SKILL.md` and the implementation, fix-cycle and documenter templates point to it. It replaces the rule that lanes never commit and the parent serializes every commit. Session evidence: 145 of 209 implementation lanes in one week ran `git commit`.
- Owner decision, 2026-11-14: the dispatch carries the admission predicates. The lead records the predicates it verified in `<task_controls>`; the implementation template states what each route records, and `references/routing-matrix.md` *Implementation routing* states the copy. The lane checks the recorded predicates and reads the routing matrix only when none are recorded or one does not hold. Session evidence: implementation lanes spent a median of 26 to 32 tool calls before the first edit.
- The implementation output contract gains a `Skills` item and a `Commits` item. Session evidence: lanes told to load a skill did not load it, and a stack-bound role loaded its owner skills after its edits.
- `scripts/check_agent_contracts.py` requires the new commit protocol and implementer sentences in place of the retired no-commit literals.

## 5.8.0 - 2026-11-14

- Task controls are checked where the lead composes a dispatch: `references/delegation-prompts.md` requires a read-back that the invocation carries a model and an effort parameter that realize the pair in `<task_controls>`. The sentence mirrors the Claude Code change; no Codex mechanics changed, because all 146 Codex dispatches that set a model matched their requested controls.
- `SKILL.md` *Dispatch discipline* counts live lanes against the runtime's concurrency limit before each spawn or follow-up, frees a slot instead of resending a call after a limit error, and re-dispatches only the remaining scope after a usage-limit error. It reads the effective limit from `agents.max_concurrent_threads_per_session` and frees a slot by closing a completed thread that Gate economics will not continue; `alaa-prompting-guide references/11-codex-runtime-features.md` owns the key, its alias and the default. Session evidence: "agent thread limit reached" stopped 11 follow-ups and 1 spawn, and 3 lanes ended on a usage limit.
- No change for the testing-doctrine preload added to the Claude Code generic implementers: Codex has no preload, and its implementation lanes already load `/alaa-testing-strategy`.

## 5.7.0 - 2026-11-14

- Four stack-bound implementation roles: `alaa-implementer-laravel`, `alaa-implementer-frontend`, `alaa-implementer-go` and `alaa-implementer-infra`. Each one names the owning skills of its stack and the testing doctrine to load before the first edit, plus the reads its surfaces trigger. `references/routing-matrix.md` *Stack-bound roles* admits them for a single-stack lane outside the mechanical and bounded branches. For such a lane they replace the generic workhorse identities. A session that does not have the role records and dispatches the generic role instead. They select neither model nor effort. Both model policies register them.
- `assets/profile-wrappers.json` accepts an optional `binding` paragraph on an implementation entry. The renderer inserts it before the contract's `Engineering baseline:` line; an entry without it renders unchanged.
- The implementation contract gains an infrastructure line in the engineering baseline and a rule to list every derived contract artifact a public-surface change left stale under boundary conflicts. Every implementer wrapper changes with it.
- The implementation dispatch template scopes the lane's covering test files, writes each resolved skill binding as a call, names the stack-bound role as the registered variant of a single-stack lane, and carries a `<baseline_failures>` field.

## 5.6.0 - 2026-11-14

- Wording rewritten for clarity, with behaviour unchanged: `SKILL.md`, the routing matrix, the model-effort policy, the gate policy, the agent catalog, the implementation template and the implementation and planner contracts now state each rule as complete sentences or numbered steps. `SKILL.md` section 7 states the render, validation and contract checks and their exit codes once, and `references/model-effort-policy.md` points to it. `SKILL.md` section 7 points to `references/installation.md` for the live grant-resolution detail that file already owns.
- Every managed role returns a fixed first line: a gate writes `VERDICT: <token>`, every other role writes `STATUS: COMPLETE`, `STATUS: INCOMPLETE` or `STATUS: BLOCKED`. `references/agent-catalog.md` *Return header* owns the lead's routing. Architecture, security, migration, observability, release, browser QA and performance gates move from role-specific labels to the `VERDICT:` line; the performance gate gains the tokens `WITHIN-BUDGET`, `OVER-BUDGET` and `INCONCLUSIVE`.
- Every role states its completion condition, returns `STATUS: BLOCKED` with the missing inputs instead of a partial judgment, and lists unassessed scope under `NOT ASSESSED`.
- Task controls: a control the subagent cannot observe is recorded as unknown and the lane continues; only an observed missing, inherited-only, unsupported or contradicted control blocks the lane.
- A lane starts no subagent of its own. The implementation contract states it, and the lead owns every dispatch and its allocation.
- The exceptional-model implementer identities state their admission condition in the description.
- The final report is written for a reader who saw no tool call.
- The contract, release, interface, adversarial and spec-analyst dispatch templates defer to the role's native output contract instead of restating it.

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
- Project canonical bounded implementation profiles and revised workload admissions. Source consistency does not prove calibration or installed activation.


## 5.2.0 - 2026-10-08

- Allow direct automatic mechanical implementation only with exact transformation/exclusions, finite enumerated existing-file scope, expected result, settled design and cheap discriminating checks; file count alone does not decide.
- Preserve workhorse/exceptional routes, normal implementation authority and independent gates; stop and reclassify remaining work if mechanical fit ceases.


## 5.1.0 - 2026-10-08

- Select implementation profiles directly from a grounded plan, with real medium/high workhorse and read-only planner variants.
- Exceptional implementation requires applicable high-workhorse inadequacy or explicit user selection; no speculative complexity promotion or trial ladder.
- Render implementation/planner variants from shared contracts and canonical pins; preserve reviewer generation and consolidated independent gates.

## 5.0.0 - 2026-10-05

- Rename the difficult implementation role from `alaa-implementer-sol` to `alaa-implementer-astra`. Update dispatch callers to the new identifier; no source alias is retained. The model, effort, grants and routing behavior are unchanged.
- Align the canonical policy, agent inventory, references and generated manifest with the new identifier. Installed definitions require an explicitly authorized update; the existing installers do not retire the old wrapper automatically.

## 4.2.1 - 2026-10-05

- Require decision-specific evidence for difficult implementation; sensitive surfaces and instruction edits with settled designs remain default work.
- Reassess remaining work at assignment, material-change, and fix-cycle boundaries. Preserve evidence and gates during serialized writer handoffs; pipeline-profile escalation remains separate.
- Remove sensitivity-only failure escalation and align role descriptions and dispatch evidence with the routing owner. Preserve role identifiers, model/effort pins, and grants.

## 4.2.0 - 2026-10-02

- Phase A adds an existing-infrastructure check: before the plan approves a lane that creates a container image, toolchain, chart, CI include or template, generator, hook pack, or a script meant for reuse by more than one repository or pipeline, the main thread asks `/alaa-memory-os` whether existing infrastructure already provides it, verifies each hit in the owning repository, records `found` or `none` with evidence in the plan, and carries that answer in the lane's dispatch. A run had designed a tools image that an existing CI job image already provided, because no step asked.
- `alaa-researcher`, `alaa-explorer`, and `alaa-architecture-critic` hold the read-only Hindsight set (page search, page read, page list, reflect) and no write tool; the grant checker enforces the exact set. Installed agents receive it only after an authorized reinstall.

## 4.1.0 - 2026-09-30

- Move existing Sol Codex role pins to GPT-6.1 Sol following OpenAI's current coding-agent recommendation. Preserve role instructions, effort levels, and MCP grants. Calibration remains unrun; no project-specific quality advantage is claimed.

## 4.0.0 - 2026-09-25

- Require explicit installation and commit authority; activation only inspects availability. Integration applies only when requested and authorized; local-only work has no merge prompt.
- Add instruction-contract review and agent-evaluation design duties; preserve independent gates.
- Verdict/status or outcome now comes before configured/requested and observed metadata. Unobservable identity is unknown; consumers must stop expecting an identity assertion on line one.
- Inspect effective sandbox and tool grants instead of claiming enforcement from role metadata.
- Use canonical owner policy for agent pins; add a deep correctness-review profile rendered with the standard profile from one contract. Validate deterministic wrappers and version/hash manifest before installation.

## 3.6.0

- The final report now states four completion-lifecycle states independently — `IMPLEMENTED`, `MERGE_CANDIDATE`, `RELEASE_CANDIDATE`, `PUBLISHED` — each with its own verdict, in place of the single final-verdict line. One verdict left a run that was committed and reviewed indistinguishable from one that was merely written, and it let a blocker at the release end erase proof already earned at the implementation end. `alaa-workflow references/workspace-and-integration.md` owns what earns each state, that a later state's blocker never unproves an earlier one, and that a release is requested rather than inferred from an implementation request; this skill names the four states and defines none of them.
- Added a repository checker that fails when a lifecycle state is defined outside its owner or is missing from either orchestrator's final report, so the two reports cannot drift apart or grow a second copy of the definitions.

## 3.5.1

- The installers replace a differing agent TOML outright and keep no backup. Both platform installers previously copied any differing same-named file into `.alaa-codex-orchestrator-backups/<timestamp>/`, which left an unmanaged second copy of a definition that is already under version control. The atomic temp-file-and-replace path, the hash verification, and the install lock are unchanged; only the retained copy is gone, and `BackupDirectory` has left the installer's JSON result.
- Fixed the Windows agent installer, which threw on every file it had to update. `[System.IO.File]::Replace` requires a backup filename and PowerShell binds a `$null` argument to an empty string, so the call failed with "The path is empty" the moment a differing same-named file existed — leaving the backup directory it had just created as the only trace. Reproduced against the committed 3.5.0 tree before the fix. The staging copy, its hash check, and the post-install hash check are unchanged; the replace itself is now `Move-Item -Force`.
- The skill installers no longer retain the directory they replaced. They still move it aside so a failed swap can be undone, and now remove it once the swap succeeds; `PreviousSkillBackup` has left their JSON result.

## 3.5.0

- Phase A is now a planning phase rather than an evidence phase, and it never skips. It sets up the workspace, chooses the solution and names the alternatives it rejected, decides the data representation and the complexity bound where either exists, then writes the plan through `$alaa-workflow` as one checklist with a box per subtask. A decomposition written before the solution is chosen decomposes the wrong solution, and every lane afterwards inherits that mistake.
- Added execution profiles. `lean`, `standard`, and `hardened` size the pipeline to the finished plan, so a bounded one-lane change no longer pays the full dispatch cost. `lean` drops the reviewer dispatch, never the review: the main thread did not write the diff, so it remains an independent authority over it. Escalation is one-way, and `references/verification-and-gates.md` carries the profile-to-gate mapping.
- Verification is now tiered by what changed. Lanes run the focused tier only, the verifier runs the affected tier once per phase, and the exhaustive tier — full suite, race, end-to-end, highest proof levels — runs exactly once, on the final candidate, after documentation lands. A result stays citable while the tree, the tool versions, the environment, and the flags are unchanged; `$alaa-testing-strategy` owns the tiers and the four validity conditions. The previous shape let several agents re-run the same heavy suites against an unchanged tree, which cost the most and proved the least.
- A failure is classified before it is repaired. `references/failure-taxonomy.md` gained host-environment sub-classes — shell parsing, container runtime, permission and lock, absent executable, stale cache — each with its discriminator, so a product edit is never made against an environment block.
- Replaced "never commit unless requested" with a commit protocol. Each run works on its own branch off a recorded base, refuses to start on a tree dirty with someone else's changes, commits at every completed subtask, and merges into the base only after the user confirms. New Phase F owns that handshake, including base-into-branch conflict resolution, the re-run the merged tree requires, and worktree removal. `alaa-workflow references/workspace-and-integration.md` owns the rules.
- Documentation now carries a size grade. The documenter reaches green, accepts yellow or orange only for the stated reasons, and never leaves a red document behind; `alaa-repo-docs references/15-document-size-and-clustering.md` owns the thresholds.
- Every dispatch now carries a return contract with a line bound, and bulky output goes to the artifact directory as a path rather than into the conversation. An unbounded child return is the most common way a main thread's context is flooded, and that cost is charged on every remaining turn.
- Scoped plan writing to orchestrator mode. Advisor mode answers a plan, critique, or review request in the reply and creates no branch, commit, or plan file unless the user asks, because a request to think about the work is not authorization to change the tree.
- Stopped the `lean` profile from naming which specialists it excludes. Its exclusion list did not cover every Phase D trigger — a one-lane retry or background-job change qualified as `lean` while still needing the observability reviewer — and any such list is a second copy of the routing matrix that goes stale. The profile now decides how gate 4 is performed and how much ceremony the phases carry; gate 5 stays conditional at every profile, on the triggers `references/routing-matrix.md` owns and nowhere else.
- Moved base integration ahead of the exhaustive tier. The tier ran on the final candidate and the base was merged in afterwards, so a base that advanced conflict-free reached the merge with evidence that described a different tree. Phase E now integrates first and records the base commit it observed, and Phase F reruns only when the base advanced past that commit. `$alaa-testing-strategy` owns the invariant: the exhaustive tier runs on the tree that will land, and a clean integration invalidates it exactly as a conflicted one does, because no conflict means no edit was needed rather than that the combination was observed.
- Replaced six copies of the document size ladder — both skill bodies, both documenter agents, both dispatch templates — with a route to `alaa-repo-docs references/15-document-size-and-clustering.md`. The copies also said never leave a red document behind while the owner permits one with explicit human approval, so the duplicate was already deciding something it does not own. The documentation gate now consumes that skill's measuring command and its exit codes instead of restating its thresholds.
- Added a run-accounting line to the final report: agents dispatched and distinct roles among them, checks run versus cited, and the branch span from the plan's creation to the last commit. Every figure already exists in the roster, the evidence table, or the git reconciliation that step 6 performs anyway, so the accounting adds no command and no bookkeeping — a run that measures its own slowness by being slower has answered nothing. No budget is stated for any of the three, because a threshold invented here would be enforced everywhere and grounded nowhere; they are diagnostic together, and the previous shape left a slow run with no evidence at all about why.
- Restructured both bodies. Phase detail, the intake list, and the cross-phase curation step moved into `references/verification-and-gates.md`, which now owns the pipeline as well as the gates — the phases are the gate order, and the separate ten-item gate list it used to carry was a second ordering of the same pipeline. The body keeps the phase table, the profiles, the report shape, and the authority boundaries. `SKILL.md` went from 223 lines to 163, below the 182 it started this batch at, so the capabilities added here cost less always-loaded context than what preceded them.
- Folded the specialist trigger list out of the body and named each agent in its own `references/routing-matrix.md` section instead, which is where the trigger already lived. Pruned the anti-pattern list from 24 entries to 19 by merging pairs and dropping those that only restated a rule stated above them.
- Routed every specialist condition to `references/routing-matrix.md` and left none behind. The pipeline named the moment and the agent but also restated the trigger, and each restatement was narrower than the owner: security had become "trust-boundary changes" against twelve named conditions, and the dependency auditor had lost replacement, lockfile drift, and transitive shift. A shorter local copy of a trigger list does not read as a summary at dispatch time — it reads as the list, and the conditions it dropped become gates nobody ran. Five further copies were found in the same class and removed with it.
- Stated that every profile runs all six phases. The profile table had implied `lean` skips phases while the text said the six-phase shape was not mandatory, leaving no way to determine which phases `lean` actually runs. A phase skipped is a gate skipped and no profile holds that authority: `lean` removes dispatches, not phases.
- Removed a second copy of the dispatch return contract from section 3; `Bound every return` in section 2 owns it.
- Closed five contract defects a second review found, three of them introduced by the restructure above. The pipeline heading had lost the word that scoped it to orchestrator mode, so Phases A, B, and F read as instructions in advisor mode, where creating a branch and committing are forbidden. Phase C's exit condition read "`PASS` or classified", which let a classified `PRODUCT-FAILURE` satisfy it and Phase D begin on known-failing verification; it now requires `PASS` or a phase that ended blocked with the failure's owner named. And the anti-pattern list still called running the full pipeline under `lean` a defect while the profile section said every profile runs all six phases — `lean` removes dispatches, never phases, and all three statements now say that.
- Reduced the agent catalog's `Trigger` column to a `Subject` column that decides nothing. It was a second, shorter trigger list — security lost sessions, downloads, command construction, serialization, and privileged operations against the matrix's twelve conditions — and a roster line read as a trigger under-fires, because the conditions it leaves out are still conditions.
- Split the adversarial reviewer's two trigger arms, which are not interchangeable. The blast-radius arm is known in Phase A and selects the `hardened` profile; the conflicting-verdict arm is discovered in Phase D and fires the reviewer inside the profile already running. Treating them as one made a Phase D discovery reselect the profile retroactively and demand a Phase A gate the run had already passed.

## 3.4.1

- Removed the routing-owned Laravel Boost hardening rule. Read-only lanes retain exact question-scoped Boost allowlists, while implementation lanes inherit Boost's native surface; this orchestrator no longer denies `tinker` or `record-rule` or claims they must be switched off at the server.

## 3.4.0

- Replaced partial per-server MCP tables with marked transport-neutral templates. Partial tables had no transport and were rejected by Codex as malformed, while omission and empty maps inherit the parent configuration.
- Made both installers resolve the live parent inventory, preserve each server's transport discriminator, materialize the catalog's exact per-role grant, disable unassigned servers, validate the resolved files, and record an inventory fingerprint.
- Changed the grant checker to distinguish portable templates from resolved roles and added omission, missing-server, enabled-server, and partial-transport red fixtures.
- Updated status and bootstrap checks for materialized files and live inventory drift, and removed the installer bootstrap's count-only fallback when Python is unavailable.
- Wired the grant checker into pack validation and documented its exact command and exit-code contract in the skill body.

## 3.3.0

- Every agent file now fixes the code-intelligence servers its role may reach. A role that cannot ask a server's question no longer holds it, and the tool descriptions it never used stop arriving in that role's window on every dispatch. `references/agent-catalog.md` records the assignment; `$alaa-code-intelligence-routing` owns the grant classes behind it.
- Read-only review lanes receive Serena tools by exact name rather than the whole server. An MCP server is a separate process, so `sandbox_mode = "read-only"` never constrained it — a lane declared read-only could still rename or delete a symbol repository-wide. The allow list is the only form of that boundary that holds.
- Removed Serena's shell tool from the implementation lanes. They already run commands under the sandbox and approval policy, and a second path to the shell that bypasses those rules is a hole rather than a capability.
- A lane's grant is now an anti-pattern to widen inside a dispatch. It belongs in the agent file, which is also what a reinstall restores.
- Gave `alaa-documenter` a real tool allow list instead of a deny list. It previously inherited every tool in the session; it now holds exactly what a documentation lane needs.
- Framework-context access is scoped per role in composable classes — documentation and versions, live schema, URL resolution, application errors, browser surfaces — rather than one bundle, so a migration lane holds no browser logs and a browser lane holds no connection inventory. `tinker` and `record-rule` are denied in every lane and switched off at the server.
- Every lane granted a code-intelligence server keeps the ability to invoke the routing skill. A grant without the contract that chooses among the granted servers recreates the problem the grant was meant to solve, and a lane whose allow list omits the skill surface cannot act on the repository binding that tells it to.
- Added `scripts/check_agent_grants.py`. It resolves each definition the way the runtime does and fails on a read-only lane holding a mutating tool, a forbidden framework tool left reachable, a granted lane that cannot reach the routing contract, and an allow list that could refuse to launch. A parse alone never proved any of those.
- Narrowed the cross-runtime sweep exemption in `scripts/validate_pack.py` from the whole "When NOT to use" section to the single negative-routing line, so the section stays covered for anything else placed in it.

## 3.2.0

- Wired three doctrine skills into the roles that were already gated on their subjects but had no standard behind them. `alaa-architecture-critic` now reviews against `$alaa-system-design`, `alaa-test-strategist` applies `$alaa-testing-strategy`, and `alaa-performance-profiler` measures against the complexity budget `$alaa-algorithms-data-structures` owns. Each is loaded through the agent's developer instructions and named in its dispatch template, so the standard arrives with the lane rather than depending on the lead remembering it.
- Phase A now runs a design pass before implementation on three conditions the architecture critic's gate never covered — a change of data owner, a dependency added or removed between components, and a new deployable unit — so the critic reviews a design record with its decisions made instead of a plan that can only be accepted or rejected whole.
- `alaa-verifier` now names the proof level each `PASS` reached. A check run against an embedded substitute and the same check against the real engine are indistinguishable from the command line, and the level is what tells a reader whether the result needs re-running.
- Replaced the test strategist's restatement of layer placement, failure-mode ordering, and the broken-implementation challenge with a pointer to the skill that owns them, so the two cannot drift apart.

## 3.1.1

- Extended the authoring escalation criterion: the wording of these artifacts carries as much judgment as their structure. In a skill the prose is the executable logic — nothing underneath enforces what a sentence failed to say — so drafting the text is the judgment rather than the write-up of it.

## 3.1.0

- Closed a routing gap found in use: the escalation criteria were all software-shaped, so a judgment-dense lane that touched no API, boundary, migration or concurrency surface matched nothing and fell to the default implementer. Authoring or rewriting a skill, prompt, agent definition, instruction file, architecture document, or any standard other agents follow is now a named escalation criterion in its own right. The policy did not change — the criteria list now matches the policy it was always meant to serve.

## 3.0.0

Breaking revision. Re-read `references/model-effort-policy.md` before relying on any prior pin.

- New effort ladder with explicit tier ceilings: Terra is capped at `high` and Luna at `medium`; above a ceiling the correct move is to change the variant, never to raise the effort. `max` is no longer a legal pin anywhere — it survives only as a named per-invocation retry after a documented failure at `xhigh`.
- Seven lanes stepped down one effort level on the documented finding that this model generation holds quality with fewer tokens: browser QA, migration guardian, observability, release, research, test strategy, and the verifier.
- Added `references/model-effort-policy.md` as the single owner of every model and effort decision, including the lean-prompt discipline, Programmatic Tool Calling, persisted reasoning, prompt caching and Pro mode guidance.
- Five new roles, each conditionally gated: `alaa-spec-analyst` (checkable acceptance contract before dispatch), `alaa-adversarial-reviewer` (red-team lens, irreversible and high-blast-radius changes only), `alaa-api-contract-reviewer` (consumer-safe contract transitions), `alaa-dependency-auditor` (supply-chain risk), `alaa-accessibility-reviewer` (interface usability including RTL). Catalog is now 21 roles.
- Dispatch discipline: one agent per lane, never several; no subagent whose job is to double-check another subagent; dispatch text carries lane facts only, because the role already lives in the agent TOML and restating it dilutes both.
- Verification reframed explicitly as an authority boundary rather than redundancy, so gates are never skipped on the grounds that a lane already checked itself.
- Reviewer now reports every finding including uncertain and low-severity ones, leaving ranking to a downstream step, and no longer carries the adversarial lens that `alaa-adversarial-reviewer` now owns.
- Verifier hardened at `low` effort: executes exactly, never diagnoses, never adapts a command, reports blocked rather than reasoning around a failure.
- `scripts/validate_pack.py` extended: validates model and effort pins, rejects `max` pins, requires the new roles and the policy reference, and sweeps the whole pack for cross-runtime leaks.
- Manifest regenerated over all 21 agents.

## 2.1.4

- Implementers and reviewer now always apply $alaa-services-contract and $alaa-trust-gateway-auth in Ala-style repositories (cross-service posture and auth/trust-context handling), in both worlds.
- Manifest hashes refreshed over the enriched agent skill baselines.

## 2.1.3

- Escalation discipline: default down; escalation earned by decision density, never surface sensitivity or goal importance; named criterion required in dispatch and roster; when uncertain, do not escalate.
- Anti-patterns extended for habitual top-tier implementation dispatches.

## 2.1.2

- Bootstrap redesigned: one sentinel-file check per activation (.alaa-codex-orchestrator.version vs VERSION); installer runs only on first install or version change, one attempt, never blocks dispatch.
- Fixed installer empty-path failure when $PSScriptRoot is unset (robust script-root resolution with explicit -SourceDirectory fallback error).
- Both installers now write the version sentinel after installing.

## 2.1.1

- Every agent now begins its final report with a mandatory AGENT | MODEL | EFFORT identity line and flags pin mismatches.
- The orchestrator final report gained an agent roster section listing each dispatched subagent with pinned and self-reported model/effort.

## 2.1.0

- Wired the Alaa skill ecosystem into role agents: security ($alaa-security-review, $alaa-trust-gateway-auth), observability ($alaa-observability-soc), migration ($alaa-data-layer, $alaa-partitioned-table-fk-audit), release ($alaa-docker-production, $alaa-gitlab-ci-cd, $alaa-cicd-laravel-postgres, $alaa-k8s-helm), browser QA ($playwright), performance ($alaa-octane-performance, $golang-performance), test strategy ($golang-testing), architecture ($alaa-services-contract, $alaa-project-constitution).
- Added routing of durable multi-phase plan/state engagements to $alaa-workflow, with single-phase execution through this skill allowed under workflow ownership.
- Corrected the Codex concurrency config key to the documented [agents] max_threads with a freshness caveat.
- Refreshed manifest hashes.

## 2.0.0

- Added mandatory idempotent auto-install/update into `~/.codex/agents` with backups.
- Added repository explorer and split external research from repository mapping.
- Added independent verifier using low-priority resource runners.
- Added failure analyst and pre-implementation test strategist.
- Added architecture, security, migration, browser QA, performance, observability, and release specialist gates.
- Added final documentation validation gate.
- Added current `max_concurrent_threads_per_session` guidance without modifying global config.
- Added Windows and Unix low-priority runners, status checks, validation, routing, failure taxonomy, and complete dispatch templates.
- Reduced Luna documenter effort to medium and preserved `--browser chromium` as a hard user constraint.
