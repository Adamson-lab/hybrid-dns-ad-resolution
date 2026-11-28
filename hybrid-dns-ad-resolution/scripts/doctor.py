import json
from pathlib import Path
import sys


def run_doctor(root: Path) -> int:
    failures: list[str] = []
    cfg_path = root / "config" / "dns_defaults.json"
    schema_path = root / "schema" / "hybrid_dns.schema.json"
    res_dir = root / "resolvers"

    if not cfg_path.exists():
        failures.append("x missing config/dns_defaults.json")
    else:
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            if "ad-forwarder-pool" not in cfg.get("allowed_providers", []):
                failures.append("x ad-forwarder-pool missing in allowed_providers")
        except Exception as exc:
            failures.append(f"x invalid json in config/dns_defaults.json: {exc}")

    if not schema_path.exists():
        failures.append("x missing schema/hybrid_dns.schema.json")
    else:
        try:
            json.loads(schema_path.read_text(encoding="utf-8"))
        except Exception as exc:
            failures.append(f"x invalid json in schema/hybrid_dns.schema.json: {exc}")

    res_files = sorted(res_dir.glob("*.yaml")) if res_dir.exists() else []
    if not res_files:
        failures.append("x no YAML files found in resolvers/")

    if failures:
        for f in failures:
            print(f)
        return 1

    print(f"ok hybrid dns config, schema, and {len(res_files)} resolver YAML files verified")
    return 0


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[1]
    sys.exit(run_doctor(repo_root))
