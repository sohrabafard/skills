# Ownership boundary

Read this before you state a rule, choose a value or a name, or edit code on ground this skill does not own.
The named owner wins on conflict. This skill owns one thing: what `iamfarhad/laravel-rabbitmq` does.

- **The other Laravel RabbitMQ driver,** `vladimir-yuldashev/laravel-queue-rabbitmq`:
  `/alaa-laravel-job-rabbitmq`. A rule in that skill that rests on a missing feature of its driver does not
  bind a service on this driver; the owner of the underlying decision, listed below, decides it again.
- **Messaging architecture:** the transport decision, event design, fan-out, the outbox, whether a publish
  path needs a confirm, argument versus broker policy for dead-lettering and delivery limits, prefetch
  derivation, the DLQ replay procedure, and Horizon for RabbitMQ jobs: `/alaa-async-messaging`.
- **Names:** each queue, exchange, routing key and vhost in
  `alaa-services-contract references/23-queue-and-exchange-registry.md`; each log, event and metric name in
  `alaa-services-contract references/24-metric-registry.md`.
- **Numbers:** each timeout, heartbeat, retry count, prefetch value, delivery limit, pool size and grace
  period an Ala service sets, in
  `alaa-services-contract references/22-failure-load-and-deprecation-contract.md`. The defaults in this
  skill are upstream defaults.
- **Failure doctrine:** retries, backoff, deadlines, degradation and the idempotency contract:
  `/alaa-reliability-sla`.
- **Observability requirement levels, alerts and gates:** `/alaa-observability-soc`.
- **Security:** untrusted message content, TLS verification, credentials, fail-closed decisions:
  `/alaa-security-review`. Trusted headers and tenant derivation in a consumer: `/alaa-trust-gateway-auth`.
- **Deployment:** the Dockerfile and Compose or Swarm files: `/alaa-docker-production`. Chart keys, probes
  and rollout: `/alaa-k8s-helm`. Generated runtime files and `runtime/*.env` inputs:
  `/service-runtime-kit-governance`. Broker cluster, vhost and permission administration:
  `/caas-arvan-kuber`.
- **Octane worker hygiene,** cross-request state and memory drift: `/alaa-octane-performance`.
- **Test design:** layers, doubles and proof strength: `/alaa-testing-strategy`. The redelivery assertion
  set: `alaa-async-messaging references/60-telemetry-and-proof.md`.
- **Job class shape, naming and layering:** `/alaa-php-clean-code` and `/alaa-laravel-architecture`.
- **Dependency upgrade sweeps:** `/alaa-upgrade-all-packages`.
- **A design pass before implementation:** `/alaa-system-design`. **Plans and phases:** `/alaa-workflow`.
