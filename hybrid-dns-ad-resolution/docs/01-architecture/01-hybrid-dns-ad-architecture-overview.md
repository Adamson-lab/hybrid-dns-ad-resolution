# Hybrid DNS with On-Prem Active Directory Overview

Explains how declarative resolver specifications in `resolvers/*.yaml` are validated, evaluated for TTL floor, QPS capacity, latency ceiling, AD replication lag, DNSSEC/AD trust, and quorum, exported as JSON/CSV/JUnit/TXT reports, and chained into a SHA-256 ledger.

## Operational Reference

- Resolver specifications live in `resolvers/*.yaml` and are checked against `schema/hybrid_dns.schema.json`.
- Default thresholds and allowlists live in `config/dns_defaults.json`.
- Run `PYTHONPATH=src python3 -m hybriddnsctl.cli validate`, `PYTHONPATH=src python3 -m hybriddnsctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
