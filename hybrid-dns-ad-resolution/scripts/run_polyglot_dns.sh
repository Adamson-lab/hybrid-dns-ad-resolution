#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/src"

python3 -m hybriddnsctl.cli validate
python3 -m hybriddnsctl.cli compile
python3 scripts/doctor.py
python3 -m unittest discover -s tests -p "test_*.py" -v

if command -v go >/dev/null 2>&1; then
  go run src/go_dns_probe/dns_probe.go || true
fi
if command -v rustc >/dev/null 2>&1; then
  rustc src/rust_zone_signer/zone_signer.rs -o /tmp/zone_signer && /tmp/zone_signer && rm -f /tmp/zone_signer
fi
if command -v node >/dev/null 2>&1; then
  node --experimental-strip-types src/ts_failover_planner/failover_planner.ts || true
fi
