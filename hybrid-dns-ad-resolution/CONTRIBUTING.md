# Contributing

1. Add or update resolver YAML files under `resolvers/*.yaml`.
2. Validate against `schema/hybrid_dns.schema.json` and `config/dns_defaults.json`.
3. Run `PYTHONPATH=src python3 -m hybriddnsctl.cli validate`, `PYTHONPATH=src python3 -m hybriddnsctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` before submitting a pull request.
