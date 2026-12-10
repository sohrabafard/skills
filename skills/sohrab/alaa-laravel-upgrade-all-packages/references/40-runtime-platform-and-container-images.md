# Runtime platform and container images

The runtime platform is the set of versions that the service builds and runs on: the OS release, the language runtime, its extensions and the build tools. Every file that declares one of them moves in the same run, to one consistent set. A repository with no container file still has a platform: the files under *Other declarations* declare it.

`/alaa-docker-production` owns how a container file is written. This file owns only which version each token carries after an upgrade.

## Inventory

List the container files:

```bash
git ls-files | grep -iE '(^|/)(Dockerfile|Containerfile)[^/]*$|\.dockerfile$'
```

Read every line of every file. Record one row for each item below, with its stage, its current version and the place that supplies the value.

| Item | Where it appears |
|---|---|
| Stage base image | Each `FROM`: registry prefix, repository, tag, digest and stage name. Resolve an `ARG` that the reference uses to its default and to each value passed from outside |
| Image used as a source | `COPY --from=` and `RUN --mount=...,from=` that name an image, not a stage |
| OS package | Each package manager install line. Record whether the package carries a version pin |
| Runtime extension or module | Each instruction that compiles or installs an extension of the language runtime |
| Versioned tool | A version in `ARG` or `ENV`, a download URL, a checksum, and a global install by the language's package manager |
| Value supplied from outside | A build argument set by a Compose file, a CI variable or a wrapper script. The owning file is the place to change |

**Stage graph.** For each stage, record the stage or image it starts from and each stage or image it copies from. Mark each shipping target: the last stage, and every stage that a Compose file, a CI file or a script builds by name.

**Other declarations.** Search the repository for each current platform version, and record every file that states it: a CI job image, a runtime version file, a manifest key that names the runtime or the package manager, and an input of a runtime generator.

Out of scope: the image of a backing service, such as a database, a broker or a cache. It follows production, and `/alaa-services-contract` owns the shared infrastructure values. Leave the `# syntax=` directive as it is; `alaa-docker-production references/10-dockerfile-authorship.md` owns it.

## Target platform

Take each newest stable version from the publisher's release or lifecycle page and from the image's official tag list. Record the URL and the date read. `alaa-docker-production references/45-registry-and-mirrors.md` section 5 lists the pages; its dated values are not a source.

1. **Language runtime.** Choose the newest stable release. When the runtime has a long-term-support channel and the repository is on it, choose the newest release of that channel. Never choose a pre-release.
2. **OS release.** Keep the distribution and the image variant that the stage uses. Choose the newest stable release of that distribution for which the publisher ships the chosen runtime. Never choose a testing, edge or rolling release. A change of distribution or libc family is an authorship decision of `/alaa-docker-production`, not an upgrade.
3. **Holds.** The chosen pair holds only when every required extension, every versioned tool and every direct dependency has a stable release that supports it. Required extensions are the ones that a container file installs and the ones that a manifest requires. When one item has no such release, choose the newest pair that every item supports, and record the item that holds the platform back, with the publisher's statement.
4. **One platform per stage graph.** A stage that compiles an artifact and each stage that runs that artifact use the same OS release and the same runtime minor version. Reason: a native extension or a dynamically linked binary binds to the libc and the runtime ABI of its build stage. A statically linked binary is exempt; the build flags in the file are the proof. Each remaining stage moves to the newest stable release of its own image.
5. **Reference form.** Keep the registry prefix and the tag form. Write a tag that `alaa-docker-production references/10-dockerfile-authorship.md` section 5 accepts. When the file pins a digest, write the digest of the new tag, resolved through the registry that the file names.
6. **Existence.** `docker buildx imagetools inspect <full reference>` exits zero for each target reference, and its output lists every platform that the build targets. A reference that does not resolve is not a target.

A move to a new runtime line or a new OS release is a major move. Read its official migration notes under `10-version-gaps-and-guides.md` *Guides*, and enter its required changes in the plan table.

## Packages and tools on the target platform

Query the package index inside the target base image, with `docker run --rm <target reference> <package manager query>`. The index of the old release proves nothing about the new one.

- **Unpinned OS package.** Confirm that the name exists in the target release. Make no edit.
- **Pinned OS package.** The pin belongs to the old release. Write the version that the target index lists.
- **Removed or renamed package.** Take the replacement from the distribution's release notes. With no replacement, the package is blocked, and so is the OS release move.
- **Runtime extension.** Move it to its newest stable release that supports the target runtime.
- **Versioned tool.** Move it to its newest stable release that supports the target runtime, OS and architecture. Write the new checksum from the publisher's checksum file in the same edit. A version never lands without its checksum when the file verifies one.
- **Image used as a source.** Treat it as a base image: same rules, own row.
- **One value in two places.** A package manager version, a toolchain version, or a code generator and its library, when a manifest and a container file both state it: write one value in both.

## Apply

Apply the platform before the dependency resolution, because the resolver reads the runtime.

- Edit only version tokens: a tag, a digest, a version value, a pin, a checksum, a versioned URL. Change another instruction only when a guide row requires it. Record any other defect in the file as a follow-up.
- Change a value supplied from outside in its owning file, and set the container file's default to the same value.
- Move each file under *Other declarations* to the target value in the same commit as the container files.
- **Generated file.** A container file or a Compose file that `/service-runtime-kit-governance` catalogues as generated is never edited. Change the service-owned input and render again. When the value lives in the kit, the item is blocked: report the owner.
- **Base image that another repository builds.** Move only to a tag that its owner has published. The upgrade of its content belongs to its owner; `alaa-services-contract references/16-infrastructure-services-and-delivery-artifacts.md` names that owner.
- **Resolve on the target runtime.** Run the dependency resolution inside the upgraded build stage or through the repository wrapper. When only the old runtime can run locally, set the ecosystem's platform override to the target runtime and record that.

## Proof

Run each item once, in the final gate run of `30-final-gates-and-repair.md`.

- Build every shipping target through the repository's build wrapper, Compose file or bake file. Without one, run `docker build --target <stage> -f <file> <context>`. Push nothing.
- Run each container-file linter or pin checker that the repository declares.
- In each built runtime image: the runtime prints the target version, the runtime lists every required extension, and each versioned tool prints its target version.
- Run an image vulnerability scan only when the repository declares a scanner.

When the Docker daemon or the registry cannot be reached, report `image build not run: <reason>`. The run is then not complete.

## Blocked and undo

- **Blocked item.** Leave it at its current version with the publisher's evidence. Hold every item that needs the blocked version, by rule 3 and rule 4 above, and resolve the dependencies against the platform that results.
- **Mirror or private registry lacks the target tag.** Stop and ask. Copying an image into a registry is an effect outside the working tree.
- **Undo.** `git restore --source=<branch-point-commit> -- <each changed file>`, then build again.
