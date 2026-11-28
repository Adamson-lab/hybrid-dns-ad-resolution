from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from hybriddnsctl.cli import (
    compile_dns_artifacts,
    parse_flat_yaml,
    run_validate,
    validate_dns_spec,
)
from hybriddnsctl.evaluator import evaluate_all_resolvers, evaluate_dns_spec
from ledger.dns_chain import HybridDnsAuditLedger
from scripts.doctor import run_doctor


class TestHybridDnsAdResolution(unittest.TestCase):
    def test_validation_positive_and_negative_cases(self) -> None:
        valid = {
            "resolver_id": "dns-ad-test-001",
            "provider": "ad-forwarder-pool",
            "environment": "ad-site",
            "protocol": "AD_RPC_TCP_UDP",
            "ad_domain": "corp.adamson.internal",
            "cloud_zone": "aws.corp.adamson.internal",
            "node_count": 6,
            "quorum_nodes_online": 5,
            "configured_ttl_sec": 120,
            "min_ttl_floor_sec": 30,
            "target_qps": 25000,
            "measured_qps": 29400,
            "max_latency_ms": 15.0,
            "measured_latency_ms": 4.8,
            "replication_lag_sec": 12,
            "max_replication_lag_sec": 120,
            "dnssec_validated": True,
            "ad_trust_healthy": True,
            "owner_team": "identity-dns",
        }
        ok, errs = validate_dns_spec(valid)
        self.assertTrue(ok, errs)

        invalid = {
            "resolver_id": "x",
            "provider": "unknown-dns",
            "environment": "sandbox",
            "protocol": "TELNET_23",
            "ad_domain": "a",
            "cloud_zone": "b",
            "node_count": 1,
            "quorum_nodes_online": 0,
            "configured_ttl_sec": 0,
            "min_ttl_floor_sec": 1,
            "target_qps": 10,
            "measured_qps": -5,
            "max_latency_ms": 0.01,
            "measured_latency_ms": -1.0,
            "replication_lag_sec": -1,
            "max_replication_lag_sec": 0,
            "dnssec_validated": "yes",
            "ad_trust_healthy": 1,
            "owner_team": "a",
        }
        bad_ok, bad_errs = validate_dns_spec(invalid)
        self.assertFalse(bad_ok)
        self.assertGreaterEqual(len(bad_errs), 12)

    def test_ttl_qps_latency_replication_dnssec_trust_and_quorum(self) -> None:
        healthy_spec = {
            "resolver_id": "dns-ok-001",
            "provider": "cloud-private-resolver",
            "environment": "prod",
            "protocol": "DOT_853",
            "ad_domain": "corp.adamson.internal",
            "cloud_zone": "privatelink.us-east-1.amazonaws.com",
            "node_count": 6,
            "quorum_nodes_online": 5,
            "configured_ttl_sec": 60,
            "min_ttl_floor_sec": 30,
            "target_qps": 40000,
            "measured_qps": 46500,
            "max_latency_ms": 12.0,
            "measured_latency_ms": 3.9,
            "replication_lag_sec": 8,
            "max_replication_lag_sec": 90,
            "dnssec_validated": True,
            "ad_trust_healthy": True,
            "owner_team": "cloud-dns-core",
        }
        res_ok = evaluate_dns_spec(healthy_spec)
        self.assertEqual(res_ok.status, "PASS")
        self.assertTrue(res_ok.quorum_healthy)

        broken_spec = {
            "resolver_id": "dns-fail-001",
            "provider": "dnssec-key-signer",
            "environment": "prod",
            "protocol": "DOT_853",
            "ad_domain": "corp.adamson.internal",
            "cloud_zone": "signed.adamson.example",
            "node_count": 6,
            "quorum_nodes_online": 1,
            "configured_ttl_sec": 10,
            "min_ttl_floor_sec": 60,
            "target_qps": 50000,
            "measured_qps": 9000,
            "max_latency_ms": 10.0,
            "measured_latency_ms": 35.0,
            "replication_lag_sec": 600,
            "max_replication_lag_sec": 120,
            "dnssec_validated": False,
            "ad_trust_healthy": False,
            "owner_team": "dns-secops",
        }
        res_bad = evaluate_dns_spec(broken_spec)
        self.assertEqual(res_bad.status, "FAIL")
        self.assertFalse(res_bad.ttl_within_sla)
        self.assertFalse(res_bad.qps_within_sla)
        self.assertFalse(res_bad.latency_within_sla)
        self.assertFalse(res_bad.replication_within_sla)
        self.assertFalse(res_bad.dnssec_validated)
        self.assertFalse(res_bad.ad_trust_healthy)
        self.assertFalse(res_bad.quorum_healthy)

    def test_compile_and_ledger_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "resolvers").mkdir()
            (root / "resolvers" / "r1.yaml").write_text(
                "resolver_id: dns-tmp-001\n"
                "provider: ad-forwarder-pool\n"
                "environment: ad-site\n"
                "protocol: AD_RPC_TCP_UDP\n"
                "ad_domain: corp.adamson.internal\n"
                "cloud_zone: aws.corp.adamson.internal\n"
                "node_count: 4\n"
                "quorum_nodes_online: 3\n"
                "configured_ttl_sec: 120\n"
                "min_ttl_floor_sec: 30\n"
                "target_qps: 10000\n"
                "measured_qps: 12500\n"
                "max_latency_ms: 15.0\n"
                "measured_latency_ms: 4.2\n"
                "replication_lag_sec: 10\n"
                "max_replication_lag_sec: 120\n"
                "dnssec_validated: true\n"
                "ad_trust_healthy: true\n"
                "owner_team: identity-dns\n",
                encoding="utf-8",
            )
            summary = compile_dns_artifacts(root)
            self.assertEqual(summary["total_resolvers"], 1)
            self.assertEqual(summary["passed_count"], 1)
            self.assertTrue(summary["chain_valid"])
            self.assertTrue((root / summary["matrix_csv"]).exists())
            self.assertTrue((root / summary["junit_xml"]).exists())
            self.assertTrue((root / summary["summary_txt"]).exists())
            junit_text = (root / summary["junit_xml"]).read_text(encoding="utf-8")
            self.assertIn('tests="1" failures="0"', junit_text)

        ledger = HybridDnsAuditLedger()
        ledger.append("evaluated_hybrid_dns", "dns-tmp-001", {"status": "PASS"})
        self.assertTrue(ledger.verify()[0])

        ledger._entries[0] = ledger._entries[0].__class__(
            seq=1,
            prev_hash="0" * 64,
            operation="evaluated_hybrid_dns",
            resolver_id="dns-tmp-001",
            payload_json='{"status":"FAIL"}',
            entry_hash=ledger._entries[0].entry_hash,
        )
        ok, _ = ledger.verify()
        self.assertFalse(ok)

    def test_doctor_validate_and_bench(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(run_doctor(root), 0)
        self.assertEqual(run_validate(root), 0)
        parsed = parse_flat_yaml("dnssec_validated: true\nnode_count: 6\nconfigured_ttl_sec: 120\n")
        self.assertEqual(parsed, {"dnssec_validated": True, "node_count": 6, "configured_ttl_sec": 120})

        sample = {
            "resolver_id": "dns-bench-001",
            "provider": "ad-forwarder-pool",
            "environment": "ad-site",
            "protocol": "AD_RPC_TCP_UDP",
            "ad_domain": "corp.adamson.internal",
            "cloud_zone": "aws.corp.adamson.internal",
            "node_count": 6,
            "quorum_nodes_online": 5,
            "configured_ttl_sec": 120,
            "min_ttl_floor_sec": 30,
            "target_qps": 25000,
            "measured_qps": 29400,
            "max_latency_ms": 15.0,
            "measured_latency_ms": 4.8,
            "replication_lag_sec": 12,
            "max_replication_lag_sec": 120,
            "dnssec_validated": True,
            "ad_trust_healthy": True,
            "owner_team": "identity-dns",
        }
        iters = 1000
        t0 = time.perf_counter()
        for _ in range(iters):
            out = evaluate_all_resolvers([sample])
            self.assertEqual(out[0].status, "PASS")
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        print(f"BENCH evaluate_all_resolvers ({iters} ops): {elapsed_ms:.2f} ms ({(elapsed_ms / iters) * 1000:.2f} us/op)")


if __name__ == "__main__":
    unittest.main()
