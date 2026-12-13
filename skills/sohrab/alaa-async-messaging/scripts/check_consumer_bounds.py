"""Check broker bounds against configured operands and effective topology evidence."""

import argparse
import json
import re
import sys
from pathlib import Path


CONTRACT = Path("deploy/service.yaml")
REGISTRY = (Path(__file__).resolve().parents[2] / "alaa-services-contract" / "references"
            / "23-queue-and-exchange-registry.md")
NAME = re.compile(r"[a-z0-9_]+(?:\.[a-z0-9_]+)+")
ROUTE_FIELDS = ("dead-letter-exchange", "dead-letter-routing-key")

INPUT_ERRORS = (OSError, ImportError, ValueError, KeyError, IndexError, TypeError, AttributeError)


def error_detail(exc):
    if isinstance(exc, OSError):
        return exc.strerror
    if isinstance(exc, (ValueError, ImportError)):
        return str(exc)
    return "missing or invalid contract, registry, or evidence field"


def name_exceptions():
    section = REGISTRY.read_text(encoding="utf-8").split("## Legacy queue naming exceptions\n", 1)[1]
    section = section.split("\n## ", 1)[0]
    rows = re.findall(r"^\| ([\w-]+) \| `([^`]+)` \| `([^`]+)` \| [^|]+ \| `(alaa-[a-z0-9]+)` \|$", section, re.M)
    if not rows:
        raise ValueError("the registry has no readable legacy-name rows")
    return {(owner.lower(), work): (failure, issue) for owner, work, failure, issue in rows}


def source_inside(root, value):
    if not isinstance(value, str) or not value:
        raise ValueError("evidence record needs a repo-relative source file")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or not (root / path).resolve().is_relative_to(root):
        raise ValueError("evidence source must be inside the service repository")
    if not (root / path).is_file():
        raise ValueError(f"evidence source does not exist: {path}")
    return path.as_posix()


def records(evidence, key, identifier):
    value = evidence[key]
    if not isinstance(value, list):
        raise ValueError(f"{key} must be a list")
    result = {}
    for item in value:
        name = item[identifier]
        if not isinstance(name, str) or not name or name in result:
            raise ValueError(f"{key} must have nonempty, unique {identifier} values")
        result[name] = item
    return result


def load_contract(root):
    # The existing fleet deploy contract carries source ownership and rendered worker queues.
    import yaml

    try:
        contract = yaml.safe_load((root / CONTRACT).read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid {CONTRACT} YAML") from exc
    if contract["apiVersion"] != "alaa.deploy/v1" or contract["kind"] != "ServiceContract":
        raise ValueError(f"{CONTRACT} is not a ServiceContract v1")
    service = contract["service"]
    if not isinstance(service, str) or not service:
        raise ValueError(f"{CONTRACT} needs a service identity")
    workers = {}
    for workload, spec in contract.get("workloads", {}).items():
        if "queueWorker" not in spec:
            continue
        queues = spec["queueWorker"]["queues"]
        if not isinstance(queues, list) or not all(isinstance(queue, str) and queue for queue in queues):
            raise ValueError(f"{CONTRACT}: invalid queue list for {workload}")
        workers[workload] = queues
    return service, workers


class Checks:
    def __init__(self):
        self.findings = []
        self.unresolved = []

    def naming(self, source, kind, name, exception=None):
        if exception:
            print(f"C3-registry-exception\t{source}\t{kind}={name} issue={exception}")
        elif not NAME.fullmatch(name):
            self.findings.append(f"C3-name-grammar\t{source}\t{kind}={name}")

    def check_dead_letter(self, source, name, queue, queues, exchanges, bindings, exception):
        route = queue.get("expected_dead_letter")
        if not isinstance(route, dict) or not all(isinstance(route.get(key), str) for key in ("queue", *ROUTE_FIELDS)):
            self.unresolved.append(f"C2\t{source}\tqueue={name} lacks an expected dead-letter destination")
            return

        failure = route["queue"]
        exchange, key = (route[field] for field in ROUTE_FIELDS)
        expected_failure = exception[0] if exception else name + ".dlq"
        if failure != expected_failure:
            self.findings.append(f"C2-dead-letter-target\t{source}\tqueue={name} expected failure queue={expected_failure}")
        actual = queue.get("effective_policy_definition")
        arguments = queue.get("arguments")
        unresolved = not isinstance(arguments, dict)
        if isinstance(arguments, dict):
            for field, expected in zip(ROUTE_FIELDS, (exchange, key)):
                argument = "x-" + field
                if argument in arguments:
                    effective = arguments[argument]
                elif isinstance(actual, dict):
                    effective = actual.get(field)
                else:
                    unresolved = True
                    continue
                if effective != expected:
                    self.findings.append(f"C2-effective-route\t{source}\tqueue={name} "
                                         f"{field} expected={expected!r} observed={effective!r}")
                    return
        if unresolved:
            self.unresolved.append(f"C2\t{source}\tqueue={name} missing effective policy or declaration arguments")

        queue_type = queue.get("type")
        if queue_type == "stream":
            self.findings.append(f"C2-effective-route\t{source}\tqueue={name} stream does not support dead-lettering")
            return
        if queue_type not in ("classic", "quorum"):
            self.unresolved.append(f"C2\t{source}\tqueue={name} missing supported observed queue type")
            unresolved = True
        if exchange:
            self.naming(source, "dead-letter-exchange", exchange)
            self.naming(source, "dead-letter-routing-key", key)
            exchange_type = exchanges.get(exchange, {}).get("type")
            if not isinstance(exchange_type, str):
                self.unresolved.append(f"C2\t{source}\tqueue={name} missing observed exchange type for {exchange}")
                return
            if exchange_type != "direct":
                self.findings.append(f"C2-dead-letter-exchange\t{source}\tqueue={name} exchange={exchange} type={exchange_type}")
                return
        routed = key == failure if exchange == "" else (exchange, failure, key) in bindings
        if failure not in queues or not routed:
            self.findings.append(f"C2-effective-route\t{source}\tqueue={name} missing sink or binding for {failure!r}")
            return
        if unresolved:
            return

        print(f"C2-effective-route\t{source}\tqueue={name} exchange={exchange!r} key={key!r} sink={failure!r}")

    def check_consumer(self, source, consumer_id, consumer, *, configured):
        subject = f"{source}\tconsumer={consumer_id} queue={consumer['queue']}"
        mode = consumer.get("mode")
        if mode == "poll":
            print(f"C1-poll\t{subject} prefetch=not-applicable")
            return
        prefetch = consumer.get("prefetch_count")
        if mode == "push" and configured and consumer.get("prefetch_configured") is False:
            self.findings.append(f"C1-prefetch-unset\t{subject} uses a library default")
        elif mode != "push" or type(prefetch) is not int:
            self.unresolved.append(f"C1\t{subject} missing effective consumer mode or prefetch")
        elif prefetch <= 0:
            self.findings.append(f"C1-prefetch-unset\t{subject} prefetch={prefetch}")
        elif configured and consumer.get("prefetch_configured") is not True:
            self.unresolved.append(f"C1\t{subject} missing evidence of an explicit source prefetch")
        else:
            print(f"C1-prefetch\t{subject} prefetch={prefetch}")

    def finish(self):
        for finding in self.findings:
            print(finding)
        for unresolved in self.unresolved:
            print(f"unresolved\t{unresolved}")
        print(f"{len(self.findings)} finding(s), {len(self.unresolved)} unresolved check(s).")
        if self.findings:
            return 1
        return 2 if self.unresolved else 0


def check_vhost(root, service, evidence, exceptions, configured_names, checks):
    consumers = records(evidence, "consumers", "id")
    subscriptions = records(evidence, "subscriptions", "id")
    queues = records(evidence, "queues", "name")
    exchanges = records(evidence, "exchanges", "name")
    if not queues:
        checks.unresolved.append("no owned queue evidence; check C1–C3 manually")
    if not isinstance(evidence["bindings"], list):
        raise ValueError("bindings must be a list")
    bindings = {(row["source"], row["destination"], row["routing_key"]) for row in evidence["bindings"]
                if row["destination_type"] == "queue"}
    print(f"Evidence service={service} vhost={evidence['vhost']!r}")
    coverage = set()
    live_names = {item["queue"] for item in consumers.values()} | (configured_names & queues.keys())
    push = {identifier for identifier, item in consumers.items() if item.get("mode") == "push"}
    covered_push = set()
    subscribed_queues = {item["queue"] for item in subscriptions.values()}
    for consumer_id, consumer in consumers.items():
        source = source_inside(root, consumer["source"])
        queue = consumer["queue"]
        if not isinstance(queue, str) or not queue:
            raise ValueError("a consumer record needs an exact queue name")
        coverage.add((consumer.get("workload", consumer_id), queue))
        checks.check_consumer(source, consumer_id, consumer, configured=True)

    for subscription_id, subscription in subscriptions.items():
        name = subscription["queue"]
        checks.check_consumer("RabbitMQ subscription", subscription_id, {**subscription, "mode": "push"}, configured=False)
        consumer_id = subscription.get("consumer")
        if consumer_id not in push or consumers[consumer_id]["queue"] != name:
            checks.unresolved.append(f"C1\tqueue={name} subscription={subscription_id} lacks a configured push consumer")
            continue
        covered_push.add(consumer_id)
        expected = consumers[consumer_id].get("prefetch_count")
        actual = subscription.get("prefetch_count")
        if type(expected) is int and expected > 0 and type(actual) is int and actual > 0 and expected != actual:
            checks.findings.append(f"C1-prefetch-drift\tconsumer={consumer_id} subscription={subscription_id} "
                                   f"expected={expected} observed={actual}")
    for consumer_id in sorted(push - covered_push):
        checks.unresolved.append(f"C1\tconsumer={consumer_id} queue={consumers[consumer_id]['queue']} "
                                 "missing observed push subscription")
    live_names |= subscribed_queues
    for name in sorted(live_names - queues.keys()):
        checks.unresolved.append(f"C2\tqueue={name} missing observed queue")
    if not consumers:
        checks.unresolved.append("no configured consumer evidence; check for push and polling consumers")

    accepted_pairs = {}
    for name, (failure, issue) in exceptions.items():
        route = queues.get(name, {}).get("expected_dead_letter")
        if (name in live_names and failure in queues and isinstance(route, dict)
                and route.get("queue") == failure):
            accepted_pairs[name] = (failure, issue)
    accepted_failures = {failure: issue for failure, issue in accepted_pairs.values()}
    for name, queue in queues.items():
        source = source_inside(root, queue["source"])
        issue = accepted_pairs[name][1] if name in accepted_pairs else accepted_failures.get(name)
        if name not in configured_names or name in exceptions:
            checks.naming(source, "queue", name, issue)
        if name in live_names or not (name in accepted_failures or name.endswith((".dlq", ".retry"))):
            checks.check_dead_letter(source, name, queue, queues, exchanges, bindings, accepted_pairs.get(name))
    for name, exchange in exchanges.items():
        checks.naming(source_inside(root, exchange["source"]), "exchange", name)
    for exchange, destination, routing_key in sorted(bindings):
        if exchange and destination in queues:
            checks.naming(queues[destination]["source"], "binding-routing-key", routing_key)
    return coverage


def check(root, evidence_paths):
    service, workers = load_contract(root)
    registry_owner = {"comment-service": "comment"}.get(service, service)
    exceptions = {name: pair for (owner, name), pair in name_exceptions().items() if owner == registry_owner}
    configured = {(worker, name) for worker, names in workers.items() for name in names}
    configured_names = {name for _, name in configured}
    checks = Checks()
    for name in sorted(configured_names):
        if name not in exceptions:
            checks.naming(CONTRACT, "work-queue", name)
    if not evidence_paths:
        checks.unresolved.append("effective consumers and routing not supplied; use --evidence or check C1–C3 manually")
        for name in sorted(configured_names & exceptions.keys()):
            checks.unresolved.append(f"C3\t{CONTRACT}\twork-queue={name} needs an observed exact work/failure pair")
        return checks.finish()

    coverage = set()
    vhosts = set()
    for path in evidence_paths:
        try:
            evidence = json.loads(path.read_text(encoding="utf-8"))
            vhost = evidence["vhost"]
            if (evidence["service"] != service or not isinstance(vhost, str) or not vhost or vhost in vhosts):
                raise ValueError("each evidence file needs the contract's service identity and a distinct nonempty vhost")
            vhosts.add(vhost)
            coverage.update(check_vhost(root, service, evidence, exceptions, configured_names, checks))
        except INPUT_ERRORS as exc:
            checks.unresolved.append(f"{path}: {error_detail(exc)}")
    for workload, name in sorted(configured - coverage):
        checks.unresolved.append(f"C1\t{CONTRACT}\tworkload={workload} queue={name} missing consumer evidence")
    return checks.finish()


def main():
    parser = argparse.ArgumentParser(
        prog="check-consumer-bounds.sh",
        description="Check configured queue names, per-consumer prefetch and effective dead-letter routing.",
        epilog="Exit 0: evidence passed. Exit 1: findings. Exit 2: incomplete input or evidence; check C1–C3 manually.",
    )
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository with deploy/service.yaml")
    parser.add_argument("--evidence", type=Path, action="append",
                        help="credential-free source/runtime evidence (repeat once per vhost)")
    parser.add_argument("--version", action="version", version="check-consumer-bounds.sh 2.0.0")
    args = parser.parse_args()
    try:
        return check(args.root.resolve(), args.evidence)
    except INPUT_ERRORS as exc:
        print(f"check-consumer-bounds: unresolved: {error_detail(exc)}; run C1–C3 manually.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
