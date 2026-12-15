# Install and support

Read this when you add the package, build or change an image or CI runtime that boots the application, or
check a PHP, Laravel or RabbitMQ version. All facts are for release `1.5.0`.

## What the package requires

From the package `composer.json`:

| Requirement | Constraint |
| --- | --- |
| PHP | `^8.2` |
| `ext-amqp` | required, any version |
| `illuminate/queue`, `illuminate/support` | `^10.0\|^11.0\|^12.0\|^13.0` |
| `ext-pcntl` | suggested; needed only when `rabbitmq:consume --num-processes` is greater than `1` |
| `laravel/horizon`, `laravel/octane` | suggested; each enables one optional integration |

The package uses native `ext-amqp` only. It ships no `php-amqplib` fallback transport.

## What upstream tests

`SUPPORT.md` is the upstream authority. `UPGRADE.md` and the comparison page list Laravel 10 and 11 as
supported without the caveat below; follow `SUPPORT.md`.

| Component | Built in CI | Best effort, not built in CI | Unsupported |
| --- | --- | --- | --- |
| Laravel | 12.x on PHP 8.2 to 8.6; 13.x on PHP 8.3 to 8.6 | 10.x, 11.x | |
| RabbitMQ | 3.13, 4.x | 3.8 to 3.12 | below 3.8 |
| Transport | `tcp`, `ssl`, `tls` | | |

Laravel 10 and 11 are not built because Composer's security-advisory policy blocks every released version of
those lines. Laravel 13 itself requires PHP 8.3 or higher.

## Install the extension

`ext-amqp` builds against the RabbitMQ C library. Install the library, then the extension.

Debian-based PHP image:

```dockerfile
RUN apt-get update \
    && apt-get install -y librabbitmq-dev libssh-dev \
    && pecl install amqp \
    && docker-php-ext-enable amqp \
    && rm -rf /var/lib/apt/lists/*
```

Alpine-based PHP image:

```dockerfile
RUN apk add --no-cache rabbitmq-c-dev autoconf make g++ \
    && pecl install amqp \
    && docker-php-ext-enable amqp
```

- When the image separates build and runtime stages, keep the runtime RabbitMQ C library in the final stage.
  The extension loads it at start.
- Add `pcntl` with `docker-php-ext-install pcntl` only when a worker runs with `--num-processes` greater
  than `1`.
- On a host with PECL, the extension line is `extension=amqp.so`. The CLI and PHP-FPM read different
  `php.ini` files, and the worker runs on the CLI.

These snippets are upstream examples. `/alaa-docker-production` owns how a production Dockerfile expresses
them, and `/alaa-services-contract` owns the fleet CI image.

## Wire the package

```bash
composer require iamfarhad/laravel-rabbitmq
php artisan vendor:publish \
  --provider="iamfarhad\\LaravelRabbitMQ\\LaravelRabbitQueueServiceProvider" \
  --tag="config"
```

- The package registers its service provider and the `RabbitMQ` facade alias through Laravel package
  discovery.
- The publish step writes `<repo>/config/rabbitmq.php`. `references/config-keys.md` lists its keys.
- `QUEUE_CONNECTION=rabbitmq` makes it the default connection. Before you set one global connection in a
  service that also runs a Redis queue, read
  `alaa-async-messaging references/70-laravel-redis-and-horizon.md`.

## Verify

Run each command in the runtime that will run the workers, not on the build host:

```bash
php -m | grep amqp
php --ri amqp
composer check-platform-reqs
php artisan queue:work rabbitmq --queue=default --once
```

The last command needs a reachable broker and processes at most one job.

## Install failures

| Symptom | Cause | Action |
| --- | --- | --- |
| `Class AMQPConnection not found` | `ext-amqp` is not loaded in this PHP runtime | Install and enable it, then run `php -m \| grep amqp` in that runtime |
| Composer reports that `ext-amqp` is missing | The PHP binary that runs Composer has no extension | Compare `which php`, `php --ini` and `php -m` with the worker runtime |
| Web requests work and workers fail | The CLI `php.ini` does not enable `amqp` | Enable it for the CLI runtime |
| The extension is installed and workers still fail | The process manager runs the old process | Restart PHP-FPM and the worker process manager |
| A parallel worker reports that `pcntl` is required | `--num-processes` is greater than `1` without `ext-pcntl` | Install `ext-pcntl`, or run one process per container |

## Connect cost

One connection attempt can take seconds when the broker is silent.
`alaa-async-messaging references/20-publishing-and-the-outbox.md` records the handshake time measured with
`ext-amqp` 2.1.2 and this driver's connection retries. Read it before you place a first connect on a
latency-bound path.
