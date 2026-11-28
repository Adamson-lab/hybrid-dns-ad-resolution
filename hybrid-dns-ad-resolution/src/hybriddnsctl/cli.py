import argparse
import csv
import json
from pathlib import Path
import sys
from typing import Any

from hybriddnsctl.evaluator import evaluate_all_resolvers
from ledger.dns_chain import HybridDnsAuditLedger

ALLOWED_PROVIDERS = {
    "ad-forwarder-pool",
    "cloud-private-resolver",
    "split-horizon-router",
    "dnssec-key-signer",
}
ALLOWED_PROTOCOLS = {"DNS_UDP_TCP_53", "DOT_853", "DOH_443", "AD_RPC_TCP_UDP"}
ALLOWED_ENVIRONMENTS = {"prod", "staging", "dev", "ad-site", "dr-failover"}

REQUIRED_KEYS = {
    "resolver_id",
    "provider",
    "environment",
    "protocol",
    "ad_domain",
    "cloud_zone",
    "node_count",
    "quorum_nodes_online",
    "configured_ttl_sec",
    "min_ttl_floor_sec",
    "target_qps",
    "measured_qps",
    "max_latency_ms",
    "measured_latency_ms",
    "replication_lag_sec",
    "max_replication_lag_sec",
    "dnssec_validated",
    "ad_trust_healthy",
    "owner_team",
}


def parse_flat_yaml(text: str) -> dict[str, Any]:
    parsed: dict[str, Any] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip()
        val = v.strip().strip('"').strip("'")
        if val.lower() == "true":
            parsed[key] = True
        elif val.lower() == "false":
            parsed[key] = False
        else:
            try:
                parsed[key] = int(val)
            except ValueError:
                try:
                    parsed[key] = float(val)
                except ValueError:
                    parsed[key] = val
    return parsed


def validate_dns_spec(spec: dict[str, Any]) -> tuple[bool, list[str]]:
    errors: list[str] = []
    missing = sorted(REQUIRED_KEYS - set(spec.keys()))
    if missing:
        errors.append(f"missing required keys: {', '.join(missing)}")
        return False, errors

    extra = sorted(set(spec.keys()) - REQUIRED_KEYS)
    if extra:
        errors.append(f"unexpected keys: {', '.join(extra)}")

    if len(str(spec["resolver_id"])) < 4:
        errors.append("resolver_id must be at least 4 characters")

    provider = str(spec["provider"])
    if provider not in ALLOWED_PROVIDERS:
        errors.append(f"unsupported provider: {provider}")

    env = str(spec["environment"])
    if env not in ALLOWED_ENVIRONMENTS:
        errors.append(f"unsupported environment: {env}")

    proto = str(spec["protocol"])
    if proto not in ALLOWED_PROTOCOLS:
        errors.append(f"unsupported protocol: {proto}")

    if len(str(spec["ad_domain"])) < 3:
        errors.append("ad_domain must be at least 3 characters")
    if len(str(spec["cloud_zone"])) < 3:
        errors.append("cloud_zone must be at least 3 characters")

    node_cnt = spec["node_count"]
    if type(node_cnt) is not int or node_cnt < 2 or node_cnt > 32:
        errors.append("node_count must be an integer between 2 and 32")

    quorum_on = spec["quorum_nodes_online"]
    if type(quorum_on) is not int or quorum_on < 1 or quorum_on > 32:
        errors.append("quorum_nodes_online must be an integer between 1 and 32")

    for flag_key in ("dnssec_validated", "ad_trust_healthy"):
        if type(spec[flag_key]) is not bool:
            errors.append(f"{flag_key} must be a boolean")

    for int_key, lo, hi in (
        ("configured_ttl_sec", 1, 86400),
        ("min_ttl_floor_sec", 5, 3600),
        ("target_qps", 100, 10000000),
        ("measured_qps", 0, 10000000),
        ("replication_lag_sec", 0, 86400),
        ("max_replication_lag_sec", 1, 86400),
    ):
        val = spec[int_key]
        if type(val) is not int or val < lo or val > hi:
            errors.append(f"{int_key} must be an integer between {lo} and {hi}")

    for num_key, lo, hi in (
        ("max_latency_ms", 0.1, 2000.0),
        ("measured_latency_ms", 0.0, 2000.0),
    ):
        val = spec[num_key]
        if type(val) not in (int, float) or float(val) < lo or float(val) > hi:
            errors.append(f"{num_key} must be a number between {lo} and {hi}")

    if len(str(spec["owner_team"])) < 2:
        errors.append("owner_team must be at least 2 characters")

    return (len(errors) == 0), errors


def load_dns_specs(root: Path) -> tuple[bool, list[dict[str, Any]], list[str]]:
    res_dir = root / "resolvers"
    issues: list[str] = []
    if not res_dir.exists():
        return False, [], ["resolvers/ directory missing"]

    files = sorted(res_dir.glob("*.yaml"))
    if not files:
        return False, [], ["no YAML resolver specs found in resolvers/"]

    specs: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for path in files:
        data = parse_flat_yaml(path.read_text(encoding="utf-8"))
        ok, errs = validate_dns_spec(data)
        if not ok:
            issues.append(f"{path.stem}: {'; '.join(errs)}")
            continue
        rid = str(data["resolver_id"])
        if rid in seen_ids:
            issues.append(f"duplicate resolver_id: {rid}")
            continue
        seen_ids.add(rid)
        specs.append(data)

    return (len(issues) == 0), specs, issues


def compile_dns_artifacts(root: Path) -> dict[str, Any]:
    ok, specs, issues = load_dns_specs(root)
    if not ok:
        raise ValueError("; ".join(issues))

    results = evaluate_all_resolvers(specs)
    gen_dir = root / "generated"
    unified_dir = gen_dir / "unified-reports"
    unified_dir.mkdir(parents=True, exist_ok=True)

    ledger = HybridDnsAuditLedger()
    passed_count = 0
    failed_count = 0
    written_files: list[str] = []
    junit_cases: list[str] = []
    summary_lines: list[str] = [
        "HYBRID DNS RESOLUTION WITH ON-PREM ACTIVE DIRECTORY — EXECUTION SUMMARY",
        "=" * 78,
    ]

    for res in results:
        if res.status == "PASS":
            passed_count += 1
        else:
            failed_count += 1

        prov_dir = gen_dir / res.provider
        prov_dir.mkdir(parents=True, exist_ok=True)
        out_path = prov_dir / f"{res.resolver_id}.json"
        payload = res.to_dict()
        out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        written_files.append(str(out_path.relative_to(root)))
        ledger.append("evaluated_hybrid_dns", res.resolver_id, payload)

        junit_cases.append(
            f'  <testcase classname="{res.provider}" name="{res.resolver_id}" time="{res.measured_latency_ms / 1000.0:.4f}"/>'
        )
        summary_lines.append(
            f"[{res.status}] {res.resolver_id} ({res.provider}/{res.protocol}) "
            f"{res.ad_domain}->{res.cloud_zone} ttl={res.configured_ttl_sec}s "
            f"qps={res.measured_qps}/{res.target_qps} lat={res.measured_latency_ms}/{res.max_latency_ms}ms "
            f"lag={res.replication_lag_sec}/{res.max_replication_lag_sec}s"
        )

    csv_path = unified_dir / "hybrid-dns-matrix.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "resolver_id",
            "provider",
            "environment",
            "protocol",
            "ad_domain",
            "cloud_zone",
            "node_count",
            "quorum_nodes_online",
            "configured_ttl_sec",
            "measured_qps",
            "target_qps",
            "measured_latency_ms",
            "max_latency_ms",
            "replication_lag_sec",
            "max_replication_lag_sec",
            "status",
            "owner_team",
            "resolver_tags",
        ])
        for res in results:
            writer.writerow([
                res.resolver_id,
                res.provider,
                res.environment,
                res.protocol,
                res.ad_domain,
                res.cloud_zone,
                res.node_count,
                res.quorum_nodes_online,
                res.configured_ttl_sec,
                res.measured_qps,
                res.target_qps,
                res.measured_latency_ms,
                res.max_latency_ms,
                res.replication_lag_sec,
                res.max_replication_lag_sec,
                res.status,
                res.owner_team,
                "|".join(res.resolver_tags),
            ])

    junit_path = unified_dir / "hybrid-dns-junit.xml"
    junit_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<testsuite name="hybrid-dns-ad-resolution" tests="{len(results)}" failures="{failed_count}" errors="0">\n'
        + "\n".join(junit_cases)
        + "\n</testsuite>\n"
    )
    junit_path.write_text(junit_xml, encoding="utf-8")

    txt_path = unified_dir / "hybrid-dns-summary.txt"
    summary_lines.append("-" * 78)
    summary_lines.append(f"TOTAL={len(results)} PASS={passed_count} FAIL={failed_count}")
    txt_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")

    ledger_report = ledger.to_report()
    ledger_path = unified_dir / "hybrid-dns-audit-ledger.json"
    ledger_path.write_text(json.dumps(ledger_report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    return {
        "total_resolvers": len(results),
        "passed_count": passed_count,
        "failed_count": failed_count,
        "chain_valid": ledger_report["chain_valid"],
        "head_hash": ledger_report["head_hash"],
        "matrix_csv": str(csv_path.relative_to(root)),
        "junit_xml": str(junit_path.relative_to(root)),
        "summary_txt": str(txt_path.relative_to(root)),
        "ledger_json": str(ledger_path.relative_to(root)),
        "compiled_resolver_files": written_files,
    }


def run_validate(root: Path) -> int:
    ok, specs, issues = load_dns_specs(root)
    if not ok:
        for err in issues:
            print(f"x {err}")
        return 1
    for s in specs:
        print(
            f"ok resolver {s['resolver_id']}: provider={s['provider']} proto={s['protocol']} "
            f"{s['ad_domain']}->{s['cloud_zone']} ttl={s['configured_ttl_sec']}s "
            f"qps={s['measured_qps']}/{s['target_qps']} lat={s['measured_latency_ms']}ms"
        )
    return 0


def run_run(root: Path) -> int:
    ok, specs, issues = load_dns_specs(root)
    if not ok:
        for err in issues:
            print(f"x {err}")
        return 1
    results = evaluate_all_resolvers(specs)
    print(json.dumps({"results": [r.to_dict() for r in results]}, indent=2))
    return 0 if all(r.status == "PASS" for r in results) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hybriddnsctl")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("run")
    sub.add_parser("compile")
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parents[2]
    if args.cmd == "validate":
        return run_validate(root)
    if args.cmd == "run":
        return run_run(root)
    if args.cmd == "compile":
        try:
            summary = compile_dns_artifacts(root)
        except ValueError as exc:
            print(f"x {exc}")
            return 1
        print(json.dumps(summary, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
