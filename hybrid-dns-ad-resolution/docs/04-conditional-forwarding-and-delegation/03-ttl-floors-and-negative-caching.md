# TTL Floors and Caching Posture

Enforcing `configured_ttl_sec >= min_ttl_floor_sec` and `>= 30s` with `cache_friendly_ttl_60s_plus` / `low_ttl_sub60s` tags.

## Operational Reference

- Resolver specifications live in `resolvers/*.yaml` and are checked against `schema/hybrid_dns.schema.json`.
- Default thresholds and allowlists live in `config/dns_defaults.json`.
- Run `PYTHONPATH=src python3 -m hybriddnsctl.cli validate`, `PYTHONPATH=src python3 -m hybriddnsctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
