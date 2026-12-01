# service-ci-kit Governance

Use this reference when a task changes a service's GitLab CI wiring, the shared `service-ci-kit` repository, the manual image release publisher, or rolls a kit release out to consumers.

## Owners

- `service-ci-kit` owns `gitlab/php-service.yml`, `gitlab/contract-and-handoff.yml`, `ci/scripts/*`, the manual-release template and renderer, and its own tests.
- A consumer owns a thin `.gitlab-ci.yml` (an `include` with a `ref:`, plus consumer-local variables and job overrides), `.releaserc.json`, `deploy/service.yaml`, its Dockerfile and `.env.example`.
- The `deploy` repository owns the handoff definition, the contract schema, and every deployment, cluster, Secret and migration job.
- `alaa-services-contract` `references/15-deployment-and-runtime-contract.md` "GitLab CI/CD baseline contract" owns the fleet CI obligations. Read it before you add, change or automate any CI. Its `references/16-infrastructure-services-and-delivery-artifacts.md` owns publisher ownership and the Milestone 1 scope.
- `alaa-gitlab-ci-cd` owns generic GitLab syntax, Runner mechanics and pipeline debugging.

## Generated files in a consumer

- `<repo>/scripts/manual-release.sh` and `<repo>/scripts/manual-release.ps1` are outputs of the kit renderer. Never edit them. Regenerate one consumer from the kit checkout with `python3 scripts/render-manual-release.py --write --consumer <repo>`, then rerun it with `--check`. For every managed consumer, run `bash scripts/sync-manual-release.sh --write`, then `--check`.
- `.service-ci-kit/` is fetched at pipeline time and is git-ignored. Never commit it.

## Change procedure

Classify first. A consumer-only change touches the `include`, its `ref:`, or the consumer-local variables and job overrides in `.gitlab-ci.yml`. A change to shared jobs, scripts or the publisher is a kit change.

1. **Kit change.** Change `service-ci-kit` only. Run `bash tests/run.sh` and require `<n> passed, 0 failed`. Before you change image labels, the handoff, or `VERSION`, read the kit's `AGENTS.md`: it owns the deploy-impact lookup and the deploy CD suite, and it reports a needed deploy change as `DEPLOY CHANGE REQUIRED:`.
2. **Release.** Run `bash scripts/release-kit.sh vX.Y.Z --dry-run`. Run the real command only with the user's explicit authorization: it commits the release files and creates an annotated local tag, and `--push` publishes both. It needs a clean `main`, entries under `CHANGELOG.md` `Unreleased`, and the deploy CD suite in `../deploy` or `--deploy-dir`.
3. **Rollout.** The rollout rule in `SKILL.md` "Goal" applies. While the Milestone 1 exception in that `alaa-services-contract` reference holds, roll out only on the user's request. Bump any `ref:` only after the tag is published. Before rollout, apply row K3 of the deploy repository's service-change-impact document, which moves deploy's kit fetch default. Two consumer sets differ: include pins live in every `.gitlab-ci.yml` that names `service-ci-kit`; manual-release copies belong to the consumers the renderer's `--consumer` choices list. In each consumer:
   - bump the include `ref:` where it has one;
   - regenerate and commit its manual-release copies where the renderer manages them;
   - update every prose mention of the old kit version, found by searching for it;
   - run its contract check, `bash scripts/contract-validate.sh`, where the consumer has one.
   Commit each consumer separately. Report a consumer you cannot update as pending, by name.

## Coupling

The current kit couples repositories: its renderer writes into sibling checkouts, every `manual-release.sh` embeds `deploy` sources, its test fixtures snapshot `deploy` and consumer files, and `deploy` repeats the kit version in its fetch default. The owner wants them removed; until that lands, keep them working. Add no new cross-repository read, copy, snapshot or parity test. Record a shared need in documentation instead.

## Include choice

Check each consumer's include file against the stack rule in `alaa-services-contract` `references/15-deployment-and-runtime-contract.md`. Report a mismatch to the user; do not switch an include silently.
