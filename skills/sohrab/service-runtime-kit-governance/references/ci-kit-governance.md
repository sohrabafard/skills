# service-ci-kit Governance

Use this reference when a task changes a service's GitLab CI wiring, the shared `service-ci-kit` repository, the manual image release publisher, or rolls a kit release out to consumers.

## Owners

- `service-ci-kit` owns `gitlab/php-service.yml`, `gitlab/contract-and-handoff.yml`, `ci/scripts/*`, the manual release publisher `scripts/manual-release.sh`, the consumer wrapper templates under `templates/consumer/`, and its own tests.
- A consumer owns a thin `.gitlab-ci.yml` (an `include` with a `ref:`, plus consumer-local variables and job overrides) or, without that include, `scripts/service-ci-kit.ref`, `.releaserc.json`, `deploy/service.yaml`, its Dockerfile and `.env.example`.
- The `deploy` repository owns the handoff definition, the contract schema, and every deployment, cluster, Secret and migration job.
- `alaa-services-contract` `references/15-deployment-and-runtime-contract.md` "GitLab CI/CD baseline contract" owns the fleet CI obligations. Read it before you add, change or automate any CI. Its `references/16-infrastructure-services-and-delivery-artifacts.md` owns publisher ownership and the Milestone 1 scope.
- `alaa-gitlab-ci-cd` owns generic GitLab syntax, Runner mechanics and pipeline debugging.

## Manual release in a consumer

This model starts with kit release `v4.0.0`. For the move to it, follow `<repo>/CHANGELOG.md` 4.0.0 "Migration" in `service-ci-kit`.

- `<repo>/scripts/manual-release.sh` and `<repo>/scripts/manual-release.ps1` are thin wrappers installed from the kit's `templates/consumer/`, byte for byte, with the `.sh` file executable. Never edit them. Request a change in `service-ci-kit`, then copy the new template into each consumer. The consumer embeds no kit or `deploy` source, and no kit tool reads or writes a consumer repository.
- The wrapper holds no kit version. The pin is the `ref:` of the `service-ci-kit` include in `.gitlab-ci.yml`. A repository without that include writes the release, for example `v4.0.0`, as the only line of `scripts/service-ci-kit.ref`. Only a stable `vMAJOR.MINOR.PATCH` pin is accepted. `<repo>/docs/readme/70-manual-image-release.md` in `service-ci-kit` owns kit resolution, publisher modes and supported repositories.
- The kit publisher pins `DEFAULT_DEPLOY_TOOLS_IMAGE` by digest. After a deploy-tools publication, update it by hand in a kit change and release; no test compares it with `deploy`. Until then, `DEPLOY_TOOLS_IMAGE` selects the newer digest.
- `.service-ci-kit/` is fetched at pipeline time and is git-ignored. Never commit it.

## Change procedure

Classify first. A consumer-only change touches the `include`, its `ref:`, `scripts/service-ci-kit.ref`, or the consumer-local variables and job overrides in `.gitlab-ci.yml`. A change to shared jobs, scripts, the publisher or the wrapper templates is a kit change.

1. **Kit change.** Change `service-ci-kit` only. Run `bash tests/run.sh` and require `<n> passed, 0 failed`. Before you change image labels, the handoff, or `VERSION`, read the kit's `AGENTS.md`: it owns the deploy-impact lookup and the deploy CD suite, and it reports a needed deploy change as `DEPLOY CHANGE REQUIRED:`.
2. **Release.** Run `bash scripts/release-kit.sh vX.Y.Z --dry-run`. Run the real command only with the user's explicit authorization: it commits the release files and creates an annotated local tag, and `--push` publishes both. It needs a clean `main`, entries under `CHANGELOG.md` `Unreleased`, and the deploy CD suite in `../deploy` or `--deploy-dir`.
3. **Rollout.** The rollout rule in `SKILL.md` "Goal" applies. While the Milestone 1 exception in that `alaa-services-contract` reference holds, roll out only on the user's request. Bump any `ref:` or `scripts/service-ci-kit.ref` only after the tag is published. Before rollout, apply row K3 of the deploy repository's service-change-impact document, which moves deploy's kit fetch default. Two consumer sets differ: include pins live in every `.gitlab-ci.yml` that names `service-ci-kit`; manual-release wrappers belong to the repositories that the kit's manual release guide lists as supported. In each consumer:
   - bump the include `ref:` where it has one; otherwise bump `scripts/service-ci-kit.ref` where it has a manual-release wrapper;
   - when the release changed `templates/consumer/`, copy both templates unchanged over its wrappers and commit them;
   - update every prose mention of the old kit version, found by searching for it;
   - run its contract check, `bash scripts/contract-validate.sh`, where the consumer has one.
   Commit each consumer separately. Report a consumer you cannot update as pending, by name.

## Coupling

`deploy` repeats the kit version in its fetch default. The owner wants that coupling removed; until that lands, keep it working through row K3. `DEFAULT_DEPLOY_TOOLS_IMAGE` is a digest copied from `deploy` by hand. The consumer wrapper may export the pinned tag from a sibling `../service-ci-kit` checkout, and `scripts/release-kit.sh` runs the `deploy` CD suite from a sibling checkout; both remain supported. Add no new cross-repository read, copy, snapshot or parity test. Record a shared need in documentation instead.

## Include choice

Check each consumer's include file against the stack rule in `alaa-services-contract` `references/15-deployment-and-runtime-contract.md`. Report a mismatch to the user; do not switch an include silently.
