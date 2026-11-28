# TTL, QPS, Latency & Replication Evaluator

Details how `src/hybriddnsctl/evaluator.py` evaluates `configured_ttl_sec`, `measured_qps`, `measured_latency_ms`, `replication_lag_sec`, `dnssec_validated`, `ad_trust_healthy`, and quorum.

## Operational Reference

- Resolver specifications live in `resolvers/*.yaml` and are checked against `schema/hybrid_dns.schema.json`.
- Default thresholds and allowlists live in `config/dns_defaults.json`.
- Run `PYTHONPATH=src python3 -m hybriddnsctl.cli validate`, `PYTHONPATH=src python3 -m hybriddnsctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
