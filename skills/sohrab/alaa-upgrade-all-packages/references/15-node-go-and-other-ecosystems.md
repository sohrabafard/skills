# Node, Go and other ecosystems

`10-version-gaps-and-guides.md`, `20-apply-and-recover.md` and `30-final-gates-and-repair.md` state the rules for every ecosystem and the commands for Composer. This file gives the commands and the differences for a manifest that is not `composer.json`. A rule those files state for Composer applies here with the equivalent command.

Command and field names below were not re-run for this file. Check each tool's `--help` before the first use, and record the tool version in the run record.

## Node: npm, pnpm, Yarn

This section covers a `package.json`, alone or beside another manifest: Vue, Quasar, Vite, TypeScript and any other Node project.

- **Manager.** The tracked lockfile names the manager: `package-lock.json`, `pnpm-lock.yaml` or `yarn.lock`. Never switch managers, and never run a second one. The `packageManager` key is a platform declaration under `40-runtime-platform-and-container-images.md`.
- **Workspace.** When a manifest uses a workspace or catalog specifier, load `/alaa-mono-package` before the first edit; it owns the specifier protocols. Never replace such a specifier with a version.
- **Inventory.** npm: `npm outdated --json`. pnpm: `pnpm outdated --format json`, with `-r` in a workspace. Yarn: read `yarn --version`, then take the outdated command from that major's help.
- **Apply.** Move every outdated direct dependency to its latest stable release in one command, then update inside the ranges so that transitive packages move. npm: `20-apply-and-recover.md` *Resolve* item 4. pnpm: `pnpm update --latest`, then `pnpm update`, each with `-r` in a workspace.
- **Packages that move together.** Move a framework and its official companions in the same resolution: the compiler, the type checker wrapper, the build plugin, the CLI and the test utilities of that framework. Set the major of the runtime's type package to the major of the target runtime.
- **Blocked package.** A peer-dependency conflict is a blocker. Record the output of `npm explain <package>` or `pnpm why <package>`, restore that package's entry, and resolve again. Never pass a conflict with `--force`, `--legacy-peer-deps` or a disabled peer check, unless the repository's committed configuration already sets it.
- **Undo.** Restore the manifest and the lockfile from the branch point, then run the manager's frozen install.
- **Gates.** For a frontend repository, `alaa-frontend-devops references/20-ci-gates-and-predicates.md` owns the gate list. Run each gate that the repository declares as a script: frozen install, lint, typecheck, unit tests and the production build. Add the manager's audit command with JSON output.
- **Boot proof.** The production build exits zero. For a server-rendered application whose framework moved a major, apply the second item of `30-final-gates-and-repair.md` *Boot proof*.

## Go modules

Load `/alaa-golang` before the first Go edit. When `go.mod` requires `alaa-go-chi`, load `/alaa-go-chi-development` before you move that module; it owns the consumer upgrade.

- **Inventory.** `go list -m -u -json all`. A direct outdated module is a row with an `Update` object and without `"Indirect": true`.
- **Major move.** From v2, a major has its own module path, so the inventory never shows it and `go get -u` never crosses it. For each direct module, read its repository's release list for a higher major. A major move changes the import path in every importing file; enter that as a plan row.
- **Toolchain.** The `go` line and the `toolchain` line are platform declarations under `40-runtime-platform-and-container-images.md`. Set them with `go get go@<target version>` and `go get toolchain@<value>`; never edit them by hand.
- **Apply.** `go get -u -t ./...`, then `go get <module path>/v<N>@latest` for each planned major move, then `go mod tidy`. When `vendor/modules.txt` is tracked, run `go mod vendor`.
- **Generated code.** A code generator and its runtime library move to the same version. Then run the repository's generate command and commit the output.
- **Blocked module.** Record the output of `go mod why -m <module>` and `go mod graph` filtered to that module. Run `go get <module>@<previous version>`, then `go mod tidy`. Never edit `go.sum` by hand, and never add a `replace` directive to force a version.
- **Undo.** Restore `go.mod`, `go.sum` and a tracked `vendor/` from the branch point, then run `go mod download`.
- **Gates.** The repository's test command, `go build ./...`, `go vet ./...`, `go mod verify`, and each linter and vulnerability scanner that the repository declares in a Makefile, a CI file or a `tool` directive. With no declared scanner, report `supply-chain audit not run: no scanner declared`.
- **Boot proof.** `go build ./...` exits zero. When the HTTP framework or the kit moved a major, apply the second item of `30-final-gates-and-repair.md` *Boot proof*.

## Another ecosystem

For a manifest that no section names, run the same procedure with that ecosystem's own tool.

- Take the commands that list outdated direct dependencies, resolve, audit and install from a lockfile from the tool's `--help` or its official documentation. Record the source.
- The manifest and the lockfile are the only dependency files you edit, and the lockfile only through the tool.
- Undo by restoring the manifest and the lockfile from the branch point, followed by a clean install from the lockfile.
- When the tool has no audit command and the repository declares no scanner, report `supply-chain audit not run: no scanner declared`.
- The gates are the test, lint, static analysis and build commands that the repository declares.
