# Four DNS Providers and Approved Protocols

Covers `ad-forwarder-pool`, `cloud-private-resolver`, `split-horizon-router`, and `dnssec-key-signer` alongside `DNS_UDP_TCP_53`, `DOT_853`, `DOH_443`, and `AD_RPC_TCP_UDP`.

## Operational Reference

- Resolver specifications live in `resolvers/*.yaml` and are checked against `schema/hybrid_dns.schema.json`.
- Default thresholds and allowlists live in `config/dns_defaults.json`.
- Run `PYTHONPATH=src python3 -m hybriddnsctl.cli validate`, `PYTHONPATH=src python3 -m hybriddnsctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
