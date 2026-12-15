# Source map

Read this when you decide which source wins, quote an upstream statement, or a freshness trigger below
fires.

## Source order, highest first

1. **Repository truth.** `<repo>/composer.lock`, `<repo>/config/rabbitmq.php`, `<repo>/config/queue.php`,
   the environment files, worker and deployment files, tests, logs, and the installed package source under
   `<repo>/vendor/iamfarhad/laravel-rabbitmq/`. Only this source describes what is running.
2. **Package source over package documentation,** when the two disagree. The upstream documents disagree
   with each other in the places listed below.
3. **The upstream CHANGELOG over `UPGRADE.md`,** for the release of a change.
4. **Official Laravel and RabbitMQ documentation** over community material.
5. **This skill.** It describes release `1.5.0` as read on 2026-12-15 and nothing later.

When `<repo>/vendor/` is empty and this skill does not answer the question, say so, and check the installed
version in an environment where the package is installed. A temporary clone inside the repository is not a
source.

## What this skill verified, and how

Upstream commit `4ed7b2eb49dcf26dc8126c6704d069f68743c646` on `master`, one documentation commit after tag
`1.5.0` (`cc124dff3ff436dc97d24283cf9cf7c3aa5239d6`), read 2026-12-15.

| Evidence | Covers |
| --- | --- |
| Read as code | `config/rabbitmq.php`; `composer.json`; `src/Console/ConsumeCommand.php`; `src/LaravelRabbitQueueServiceProvider.php`; in `src/RabbitQueue.php` the method list, `connectionConfig()` and the queue-size methods; `attempts()` in `src/Jobs/RabbitMQJob.php`; the transport and TLS lines of `src/Connection/ConnectionFactory.php`; the signatures of the five admin commands |
| Read at tags `1.4.1`, `1.4.2`, `1.4.3`, `1.4.5`, `1.5.0` | The heartbeat and prefetch defaults in `config/rabbitmq.php`, and the `--num-processes` default |
| Read as documentation only | Everything else: `README.md`, `docs/`, `SUPPORT.md`, `UPGRADE.md`, `MIGRATION.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md` |

A statement in this skill about the consumer loop, the pools, publisher confirms, transactions, RPC, the
delayed-message path, dead-letter setup or the Horizon classes comes from upstream documentation or the
CHANGELOG. Confirm it in installed source before a decision depends on it.

No test of the driver against a broker was run for this skill.

## Where upstream contradicts itself

- **Release of the large fix set.** `UPGRADE.md` files it under `1.5.0`; the CHANGELOG and the tags place it
  in `1.4.2`. `references/versions-and-upgrade.md` follows the tags.
- **Laravel 10 and 11.** `UPGRADE.md` and the comparison page call them supported; `SUPPORT.md` says best
  effort and not built in CI.
- **Baseline environment.** `README.md` shows poll mode with heartbeat `60` and read timeout `120`;
  the production guide shows consume mode with heartbeat `30` and read timeout `0`; the Octane recipe shows
  heartbeat `30` and read timeout `60`. The three agree on one rule, which `SKILL.md` constraint 2 states.
- **Supervisor example.** The production guide sets `numprocs=4` and also passes `--num-processes=1`. They
  are two separate scaling mechanisms.
- **Benchmarks.** The benchmark page is a measurement plan. It holds no result, and the benchmark commands
  in it do not exist.

## Freshness triggers

Verify against installed source and the upstream repository before you act when the task names any of:

- a version, a release, `latest`, `upgrade`, Laravel 13 or later, a PHP version, RabbitMQ 4.x, a CVE, or an
  upstream issue or pull request;
- a locked version above `1.5.0`, or `1.4.4` or `1.4.5`;
- a flag default, a config key or a method that this skill marks as read from documentation only;
- `queue:monitor`, Horizon mode, the delayed-message plugin, `x-delivery-limit`, TLS options or RPC.

Report a difference between installed source and this skill in the task report, and register the skill
correction as its own follow-up.

## Security reports

Upstream asks for a private report of a vulnerability: a GitHub Security Advisory, or an email to the
maintainer named in the package `composer.json`. Never open a public issue for one. A report states the
package version or commit, the PHP, Laravel, RabbitMQ and `ext-amqp` versions, and a reproduction with
credentials removed. Sending a report is an external action and needs the user's authorization.

## URLs

The one list for this skill; no other file repeats it.

- Package: https://github.com/iamfarhad/LaravelRabbitMQ
- Packagist: https://packagist.org/packages/iamfarhad/laravel-rabbitmq
- CHANGELOG: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/CHANGELOG.md
- Support policy: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/SUPPORT.md
- Upgrade guide: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/UPGRADE.md
- Migration guide: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/MIGRATION.md
- Security policy: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/SECURITY.md
- Installation: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/docs/installation.md
- Production deployment: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/docs/production.md
- Recipes: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/docs/recipes.md
- Compatibility: https://github.com/iamfarhad/LaravelRabbitMQ/blob/master/docs/compatibility.md
- Laravel queues: https://laravel.com/docs/queues
- RabbitMQ documentation: https://www.rabbitmq.com/docs
- Publisher confirms: https://www.rabbitmq.com/docs/confirms
- Dead-letter exchanges: https://www.rabbitmq.com/docs/dlx
- Quorum queues: https://www.rabbitmq.com/docs/quorum-queues
- Consumer prefetch: https://www.rabbitmq.com/docs/consumer-prefetch
- Heartbeats: https://www.rabbitmq.com/docs/heartbeats
