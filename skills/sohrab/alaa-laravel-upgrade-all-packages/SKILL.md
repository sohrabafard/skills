---
name: alaa-laravel-upgrade-all-packages
description: "Upgrade of every direct dependency and of the runtime platform of a repository to the latest stable, mutually compatible releases: Composer, npm, pnpm or Yarn packages, Go modules, and every container file with its stages, base images, OS release, OS packages, extensions and tools. It inventories version gaps, plans each major move from its official guide, runs the repository gates once, repairs failures in one batch without weakening a test, and updates the documentation. Use to upgrade a Laravel, Vue, Quasar, Vite, TypeScript, Go or other service and its packages, to upgrade a Dockerfile or its base image, or to act on a named advisory. Do not use for a dependency-freeze marker awaiting its owner, alaa/controlled-ops and tag or Satis publication (/alaa-controlled-ops), restructuring a Dockerfile (/alaa-docker-production), or a generated runtime file (/service-runtime-kit-governance). Deep runtime verification runs only when the owner asks for it."
---

# Alaa Laravel Upgrade All Packages

You bring a repository to the latest stable release of every direct dependency and of its runtime platform: the OS release, the language runtime, and the packages and tools of every container file. Every version that lands is compatible with every other one. You plan each major move from its official upgrade guide. You prove the result with the repository's own gates, run once at the end.

## Before the first command

Each item is a stop, not a preference.

- **Freeze marker.** A `<repo>/docs/agents/dependency-freeze.md` file or an `extra.alaa.dependency-freeze` key in `composer.json` marks a frozen dependency baseline and names its owner and reason. If either exists, change no dependency and no platform version, and report its contents. If a human says the repository is frozen and no marker exists, write the marker from the owner and reason they give, and change nothing else.
- **ControlledOps.** `"name": "alaa/controlled-ops"` in the manifest, or a run that would cut a tag or publish to Satis, belongs to `/alaa-controlled-ops`.
- **Scope.** `git ls-files | grep -E '(^|/)(composer\.json|package\.json|go\.mod)$' | grep -v '^vendor/'` lists the manifests of the ecosystems that this skill names. A tracked manifest of another ecosystem is in scope through `references/15-node-go-and-other-ecosystems.md`. `references/40-runtime-platform-and-container-images.md` *Inventory* lists the container files. Run once per manifest root and derive every path from that root. Then search `Makefile*`, the CI files and the scripts for the install, update and build commands of each tool. A hit means the repository wraps that tool: run the wrapper, because it can set flags and environment that the raw command omits.
- **Clean tree.** `git status --porcelain` is empty in the manifest root. Unrelated changes: stop and ask. A modified lockfile or installed tree from an earlier run: read `references/20-apply-and-recover.md` *Interrupted resolution* first.

## Procedure

1. **Inventory.** List every direct dependency with its current version, its latest stable version and its gap class, through `references/10-version-gaps-and-guides.md`. List every platform item the same way, through `references/40-runtime-platform-and-container-images.md`.
2. **Guides.** For each major move, read the official upgrade guide, and every intermediate guide when the gap spans several majors.
3. **Plan.** Fix the target platform first, because it decides which dependency releases can install. Then write one plan table. Check each required change against this repository and mark the ones that do not apply.
4. **Stop conditions.** Check the list below before the first mutating command.
5. **Apply.** On one branch, apply the target platform. Then raise the constraints and move everything to the latest stable release in one resolution on that platform, through `references/20-apply-and-recover.md`. Then make the code and configuration changes that the plan lists, and regenerate what the upgrade invalidated.
6. **Gates, once.** Run every repository gate one time and collect every failure into one list, through `references/30-final-gates-and-repair.md`.
7. **Repair, in one batch.** Fix the causes together, rerun the failed checks, then run every gate once more.
8. **Documentation.** Update each document that states a changed version or a changed behaviour, each regenerated artifact, and the environment example file when a guide adds a key. Touch no other document.
9. **Commit and record.** Commit in this order: platform files; manifest and lockfiles; code and configuration changes; regenerated artifacts; documentation and the run record. Replace the content of `<repo>/docs/agents/upgrade-all-packages-execution-state.md` with this run: the plan table, the versions that landed, each blocked package with its reason, each remaining advisory, each gate with its result, and each check that did not run. Carry forward, unchanged, each unexpired advisory acceptance record and each deliberate version pin with its reason. Git history holds the earlier runs.

## Stop and ask

For each case below, leave that package or platform item at its current version, continue with everything that does not depend on it, and ask the owner in the final report.

- The latest release needs a runtime version or an extension that the target platform cannot provide.
- A platform item meets a stop in `references/40-runtime-platform-and-container-images.md`: a registry that lacks the target tag, a value that a shared kit owns, or a base image that another repository builds. Leave that item, and every item that needs it, at the current version.
- A guide requires a change that stored data or running workers cannot read back: a data migration, or a new queue payload, cache, session or serialisation format.
- A `critical` or `high` advisory, or one with no severity, remains after the upgrade.
- The package manager or the publisher reports the package as abandoned.
- A required change needs a product or contract decision.

## Limits

These hold in every run. Each one removed hours of work that proved nothing about the upgrade.

- Take no test baseline before the upgrade, and repair a failing gate whatever its age.
- Create no scratch directory and copy no source tree. The branch point is the restore point.
- Write no test for the behaviour of a third-party package.
- Run no memory measurement, dependency-outage test or telemetry comparison. `references/50-runtime-verification.md` holds those checks for a run where the owner asks for them by name.
- Restructure no container file, and push no image. Record a defect in a container file as a follow-up; `/alaa-docker-production` owns how the file is written.
- Do no API contract, Postman or product documentation work, even when another loaded skill would add it. Record a finding outside the upgrade as a follow-up in the bound task store, or list it in the report.
- Run the upgrade in the lead session. Invoke the runtime orchestrator only when the owner asks for lanes.
- Run no review loop. Allow at most one review, which returns one list, repaired in one batch with no confirmation pass. A dependency audit that an orchestrator schedules is that one review.
- Load `/alaa-testing-strategy` before the gate run and the stack's clean-code skill before the first code edit. When `/alaa-workflow` applies, its plan is the plan table and its phases are the nine steps above; add none. Load another skill only when a stop condition or a failing gate names its surface.

## Named advisory

When the request names one advisory, move only the vulnerable package: raise its constraint when needed, then update that one package with its dependencies. For Composer, run `composer update <vendor/package> --with-dependencies`. Move the platform only when the fixed release requires it. Read its guide when the fix is a major move. Run steps 6 to 9 for that change alone. Do not widen the run into a full upgrade.

## Done

The run is complete when every direct dependency and every platform item is at its latest stable release or listed as blocked with its reason, the final run of every gate is green, the documentation and the run record are updated, and the commits exist. Then stop. Report a gate that did not run as not run, never as passed.

## When NOT to use

- The task writes a new container file or changes how one is structured: `/alaa-docker-production`.
- The file to change is a generated runtime file: `/service-runtime-kit-governance`.
- The repository carries a dependency-freeze marker whose named owner has not answered.
- The manifest is `alaa/controlled-ops`, or the run would cut a tag or publish to Satis: `/alaa-controlled-ops`.

## Routing

| You are about to | Read |
|---|---|
| List version gaps, decide what "latest stable" means, find or read an upgrade guide, or write the plan table | `references/10-version-gaps-and-guides.md` |
| Inventory, apply, undo or gate a `package.json`, a `go.mod`, or a manifest of an ecosystem other than Composer | `references/15-node-go-and-other-ecosystems.md` |
| Create the branch, raise constraints, resolve, record a blocked package, undo a change, recover an interrupted resolution, or regenerate artifacts | `references/20-apply-and-recover.md` |
| Run the final gates, build the failure list, repair, change a test, prove the application boots, or act on an audit finding | `references/30-final-gates-and-repair.md` |
| Inventory a container file, choose a base image, an OS release or a runtime version, move an OS package, an extension or a tool, change a file that states a runtime version, or prove an image build | `references/40-runtime-platform-and-container-images.md` |
| Run deep runtime verification that the owner asked for by name | `references/50-runtime-verification.md` |
