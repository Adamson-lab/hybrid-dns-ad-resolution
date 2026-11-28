# AWS Route 53 Private Zones & Resolvers

Bridging on-premises AD DNS with Route 53 private hosted zones and inbound/outbound endpoints.

## Operational Reference

- Resolver specifications live in `resolvers/*.yaml` and are checked against `schema/hybrid_dns.schema.json`.
- Default thresholds and allowlists live in `config/dns_defaults.json`.
- Run `PYTHONPATH=src python3 -m hybriddnsctl.cli validate`, `PYTHONPATH=src python3 -m hybriddnsctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
