"""Regression tests for the public consumer-bounds CLI."""
import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("check-consumer-bounds.sh")


class ConsumerBoundsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "deploy").mkdir()
        (self.root / "tests").mkdir()
        (self.root / "tests/history.php").write_text(
            "<?php // RabbitMQ rabbitmq:consume\n"
            "$channel->queue_declare('old-unbound-name');\n"
        )
        self.service = "content"
        self.queue = "content-events"
        self.failed = "content-events.failed"
        self.consumer = {
            "id": "worker", "source": "deploy/service.yaml", "mode": "poll", "queue": self.queue,
        }
        self.definition = {"dead-letter-exchange": "", "dead-letter-routing-key": self.failed}
        self.evidence = {
            "service": self.service, "vhost": "/test", "consumers": [self.consumer],
            "queues": [
                {"name": self.queue, "source": "deploy/service.yaml", "type": "quorum", "arguments": {},
                 "expected_dead_letter": {"queue": self.failed, **self.definition},
                 "effective_policy_definition": self.definition.copy()},
                {"name": self.failed, "source": "deploy/service.yaml", "arguments": {}},
            ],
            "exchanges": [], "bindings": [], "subscriptions": [],
        }

    def run_checker(self, *, evidence=True, extra_workloads=None, extra_evidence=None):
        # JSON is a YAML subset. Use it to avoid requiring a fixture-generation dependency.
        path = self.root / "deploy/service.yaml"
        path.write_text(json.dumps({
            "apiVersion": "alaa.deploy/v1", "kind": "ServiceContract", "service": self.service,
            "broker": {}, "workloads": {
                "worker": {"queueWorker": {"queues": [self.queue]}}, **(extra_workloads or {}),
            },
        }))
        cmd = ["sh", str(SCRIPT), "--root", str(self.root)]
        if evidence:
            data = self.root / "evidence.json"
            data.write_text(json.dumps(self.evidence))
            cmd += ["--evidence", str(data)]
        if extra_evidence:
            data = self.root / "other.json"
            data.write_text(json.dumps(extra_evidence))
            cmd += ["--evidence", str(data)]
        return subprocess.run(cmd, capture_output=True, text=True, check=False)

    def test_exact_legacy_pair_passes_without_scanning_historical_text(self):
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("alaa-644qx", result.stdout)
        self.assertNotIn("old-unbound-name", result.stdout)

    def test_second_same_source_consumer_with_unbounded_prefetch_is_reported(self):
        self.consumer.update(mode="push", prefetch_count=8, prefetch_configured=True)
        self.evidence["consumers"].append(dict(self.consumer, id="second", prefetch_count=0))
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C1-prefetch-unset", result.stdout)
        self.assertIn("consumer=second", result.stdout)
        self.assertNotIn("consumer=worker prefetch", result.stdout)

    def test_unbounded_observed_subscription_is_checked_even_if_omitted_from_source_list(self):
        self.evidence["subscriptions"] = [{"id": "extra", "queue": self.queue, "prefetch_count": 0}]
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("consumer=extra", result.stdout)
        self.assertIn("subscription=extra lacks a configured push consumer", result.stdout)

    def test_explicit_push_prefetch_matches_each_observed_subscription(self):
        self.consumer.update(mode="push", prefetch_count=8, prefetch_configured=True)
        self.evidence["subscriptions"] = [{
            "id": "delivery-one", "consumer": "worker", "queue": self.queue, "prefetch_count": 8,
        }]
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.evidence["subscriptions"][0]["prefetch_count"] = 1000
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C1-prefetch-drift", result.stdout)

    def test_positive_library_default_is_not_an_explicit_bound(self):
        self.consumer.update(mode="push", prefetch_count=1000, prefetch_configured=False)
        self.evidence["subscriptions"] = [{
            "id": "delivery-one", "consumer": "worker", "queue": self.queue, "prefetch_count": 1000,
        }]
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("uses a library default", result.stdout)

    def test_explicit_binding_requires_an_observed_direct_dead_letter_exchange(self):
        queue = self.evidence["queues"][0]
        for field in ("expected_dead_letter", "effective_policy_definition"):
            queue[field].update({"dead-letter-exchange": "content.commands.dlx",
                                 "dead-letter-routing-key": "job.failed"})
        self.evidence["bindings"] = [{"source": "content.commands.dlx", "destination": self.failed,
                                     "destination_type": "queue", "routing_key": "job.failed"}]
        result = self.run_checker()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.evidence["exchanges"] = [{"name": "content.commands.dlx", "source": "deploy/service.yaml",
                                      "type": "headers"}]
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C2-dead-letter-exchange", result.stdout)
        self.evidence["exchanges"][0]["type"] = "direct"
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_known_bad_operands_keep_exit_one_when_other_evidence_is_missing(self):
        self.consumer.update(mode="push", prefetch_configured=False)
        queue = self.evidence["queues"][0]
        queue["expected_dead_letter"]["dead-letter-exchange"] = "content.commands.dlx"
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("uses a library default", result.stdout)
        self.assertIn("C2-effective-route", result.stdout)
        self.assertIn("unresolved", result.stdout)
        self.queue = "new-invalid-queue"
        self.evidence.pop("subscriptions")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C3-name-grammar", result.stdout)
        self.assertIn("unresolved", result.stdout)

    def test_argument_can_prove_drift_without_effective_policy(self):
        queue = self.evidence["queues"][0]
        queue.pop("effective_policy_definition")
        queue["arguments"]["x-dead-letter-routing-key"] = "missing.failed"
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("observed='missing.failed'", result.stdout)
        queue["arguments"]["x-dead-letter-routing-key"] = self.failed
        result = self.run_checker()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        queue["arguments"]["x-dead-letter-exchange"] = ""
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_contract_coverage_is_across_vhosts(self):
        other = copy.deepcopy(self.evidence)
        other["vhost"] = "/other"
        queue, failure = other["queues"]
        queue["name"] = "ratings"
        queue["expected_dead_letter"].update(queue="ratings.failed", **{"dead-letter-routing-key": "ratings.failed"})
        queue["effective_policy_definition"]["dead-letter-routing-key"] = "ratings.failed"
        failure["name"] = "ratings.failed"
        other["consumers"][0].update(id="ratings-worker", queue="ratings")
        workloads = {"ratings-worker": {"queueWorker": {"queues": ["ratings"]}}}
        result = self.run_checker(extra_workloads=workloads, extra_evidence=other)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.run_checker(extra_workloads=workloads)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("workload=ratings-worker", result.stdout)

    def test_unregistered_queue_is_a_finding_even_without_broker_evidence(self):
        self.queue = "content-events-v2"
        result = self.run_checker(evidence=False)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C3-name-grammar", result.stdout)
        self.assertIn(self.queue, result.stdout)
        self.assertIn("unresolved", result.stdout)

    def test_registered_name_is_not_an_exception_for_another_owner(self):
        self.service = self.evidence["service"] = "auth"
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C3-name-grammar", result.stdout)
        self.assertNotIn("alaa-644qx", result.stdout)

    def test_legacy_pair_does_not_exempt_effective_policy(self):
        self.evidence["queues"][0]["effective_policy_definition"]["dead-letter-routing-key"] = "wrong.dlq"
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C2-effective-route", result.stdout)
        self.assertIn("alaa-644qx", result.stdout)

    def test_missing_evidence_and_unobserved_push_prefetch_are_unresolved(self):
        result = self.run_checker(evidence=False)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("unresolved", result.stdout)
        self.consumer["mode"] = "push"
        result = self.run_checker()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("consumer=worker", result.stdout)
        self.assertIn("prefetch", result.stdout)

    def test_unpaired_failure_name_and_nonexistent_sink_do_not_pass(self):
        self.evidence["queues"].pop()
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C2-effective-route", result.stdout)


if __name__ == "__main__":
    unittest.main()
