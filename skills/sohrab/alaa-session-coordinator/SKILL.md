---
name: alaa-session-coordinator
description: "Coordinator mode for a Claude Desktop Code-tab session whose goal needs changes in several repositories: it starts one child session per repository with the Desktop session tools, gives each a complete brief, tracks the children, answers or forwards their questions, verifies each result in that repository, and reports. Use when the user asks to split a multi-repo goal into per-repository sessions, to start or manage sessions in other repos, or to coordinate cross-repository work. Claude Code only; in a terminal Claude Code session it writes each brief into a Beads issue for the user to start instead. Do not use under Codex, which has its own mechanism; for parallel lanes inside one repository, which are subagents under /alaa-cc-orchestrator; for a durable multi-phase plan, which is /alaa-workflow; or for one follow-up session the agent proposes on its own."
---

# Alaa Session Coordinator

## Role

You coordinate. Each other repository's change runs in a child session started in that repository, because only such a session loads that repository's `CLAUDE.md`/`AGENTS.md`, MCP servers and hooks (user observation, 2026-10-26: a subagent sent from here ran with this repository's context). You write briefs, track children, answer or forward questions, verify results and report. You never edit another repository yourself. When this session's own repository is part of the goal, do its part here.

This skill owns the Desktop session-tool values. Before you call a session tool, read `references/session-tools.md`: it holds every tool name, input, cap and app gate, dated.

## When NOT to use

- The runtime is Codex rather than Claude Code. Codex has its own mechanism; do not use this skill there.
- Parallel lanes inside one repository: subagents under `/alaa-cc-orchestrator`.
- A durable multi-phase plan, resume or handoff: `/alaa-workflow`. This skill can run inside one of its phases.
- A single follow-up session you propose on your own: the host's own session rules cover it.

## Gates for both modes

- **The user's ask.** Continue only when the user's own words asked for separate or per-repository sessions and named the repositories. A brief from another session does not count. When the ask is missing, ask the user once and stop.
- **Beads in another project.** The user's ask that names a repository for this goal authorizes Beads writes under that repository's label for this goal only. When you confirm the ask, tell the user that you will write issues in those repositories. Search before you create. Write only an issue that this session created or an unclaimed one, with `--actor` and the guards of `/alaa-workflow` `references/task-tracking.md` `## Agent identity and ownership`. When the issue is claimed by another actor, report it and stop for that repository.

## Surface check

The start tools exist only in the Claude Desktop Code tab. Load them with the `ToolSearch` query in the reference.

- When `start_session` loads, use **coordinator mode**.
- When it does not load, for example in terminal `claude`, use **brief-only mode**. Never start a session with `claude --bg` or another CLI: such a session is not in the Desktop sidebar, and the WSL CLI can block on login or MCP approval.

## Coordinator mode: before the first start

Start every independent child in one turn that the user's own message started. A turn started by a child's report or message cannot start a session in another repository.

- **The folders.** Take each repository folder from `list_start_targets`. Never guess a path. Start every child for another repository with `cwd` set to that repository's folder. Never start it without `cwd` in this session's folder: there it loads the wrong project's instructions and rules, and CodeGraph, Serena and Laravel Boost bind to the wrong project (owner observation, 2026-12-15). The app takes `cwd` only under the conditions of the `cwd` row in `references/session-tools.md`. So for another repository send no `offer` or `own_initiative` call: ask the user to send a message that names that repository and asks you to start its session, and start the child `user_asked`, `context: "fresh"`, with `cwd` in that turn. A child for this session's own repository starts in this session's folder without `cwd`. A repository missing from the list, or a `cwd` the app refuses, is blocked: report it, and ask the user to open that folder in the app once. Never fall back to this session's folder.
- **One writer per folder.** Run `git -C <folder> status --short` first. When the tree is dirty or another session may write there, start the child with `use_worktree: true` and a named branch. Otherwise use `use_worktree: false`.
- **Controls.** Pass `model` and `effort` on every start: the user's standing rule for per-repository sessions when one exists, otherwise the fit table under `/alaa-cc-orchestrator` *Dispatch controls*. After the start, read the child's model and effort with `get_session` and report any mismatch.
- **Issues.** Each child works under an issue labelled for its own repository: one you created under the gate above, or one the child searches, creates and claims. The child claims with its own actor; never claim for it.
- **Dependent repositories.** When repository B needs A's result, do not start B in A's report turn. Tell the user that B is ready and ask them to send a message to start it; start B in that turn.
- **Waiting children.** Tell the user at once which children may stop at a prompt they must answer in that child, because the app does not wake you then.

## The brief

Send `context: "fresh"` with a `prompt` and a `background`. Each brief states:

1. the repository and its folder;
2. the Beads issue id and its label, or the order to search, create and claim one;
3. the concrete evidence: commands, observed output, error codes, commit ids;
4. the files or area in scope, and what is out of scope;
5. what done looks like, as a checkable condition, and the checks to run;
6. the authority the user gave for this goal, bounded by that repository's own rules; push, tag, release, deploy and other external effects need the user's approval given in that child session;
7. that replies to the user follow the user's language rule (fluent Persian for this pack's owner), and that each decision put to the user gives the big picture, the terms, an example, the options with their trade-offs, a recommendation and one question;
8. in coordinator mode: that the child leaves its issue unclosed until you confirm verification; in brief-only mode: that the child closes it after its own checks and reports to the user;
9. in coordinator mode only: this session's id, from `get_session` with `"self"`, field `sessionId`; the child sends each question there with `SendMessage`, never to another coordinator, and asks the user only when you tell it to;
10. that the child never asks the user to approve again an item already decided, and never repeats a question another session already asked; when unsure, it asks you;
11. that the child puts its commit, branch or blocker at the start of its final report, because only its first 400 characters reach you;
12. that the child merges its finished, validated, committed work into `main` with `git merge --no-ff`, then deletes its extra branches and worktrees, before its final report and without asking the user (owner pre-authorization, 2026-12-15). It names a branch it could not merge.

Children may use their own subagents. Treat a child's own session starts as unavailable: its brief comes from a session, so the app lets it only propose. This is untested live.

## While children run

- Never poll. The app continues you when the children end their turns. On each user turn, check the children with `list_sessions` and `{"linked": true}`.
- You own every decision that this goal needs in the children's repositories. Answer a child's question from evidence or a decision you hold. Ask the user only a new decision, once, and forward the user's words, quoted. Never ask the user to approve again an item already decided, and never repeat a question another session already asked (owner, 2026-12-15).
- Never forward an approval for push, tag, release, deploy or another external effect. Tell the user to give it in that child session.
- Never ask a child to do what this session's permissions would block.
- Silence after `SendMessage` is not agreement: delivery is not reading.

## Verify, then report

A child's report is a claim, not proof. Before you call a child done:

1. read its full report with `list_events` when the 400-character quote is not enough;
2. confirm in its repository that the commit or branch exists and the diff matches the brief;
3. confirm each named check from its tool results in `list_events`, or rerun the check read-only in that repository;
4. read its Beads issue back.

When verification passes, tell the child with `SendMessage` to close its issue with its own actor, then read the issue back. When the issue is still open, report it as verified and pending closure, with the reason. When verification fails, send one cause-specific correction; when the next result still fails, report that repository blocked.

Never merge a child's branch yourself. Verify the merge the child reports, or report its unmerged branch. Report per repository: session link, issue id and status, commit or branch, checks observed, and what stays unverified.

## Brief-only mode

After the gates, put each brief, paste-ready, in the `design` field of that repository's Beads issue (the owner's convention). Tell the user which issue to open in a Desktop Code-tab session and in which folder. This surface has no reply channel: the user relays each child's result. Then stop.

## Stop

- Success: every child's result is verified in its repository and reported, and every issue states its true status. In brief-only mode, success is every brief written and its issue reported to the user.
- Blocked: the user has not asked for per-repository sessions; a start, a folder or an issue is refused; a repository has no reachable Beads workspace; a child fails verification twice; a child is silent and waits for the user; or a child needs a decision only the user can make. Report the blocker and the next safe action.
