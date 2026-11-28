SHELL := /bin/bash

.PHONY: validate run compile test doctor evidence clean

validate:
	PYTHONPATH=src python3 -m hybriddnsctl.cli validate

run:
	PYTHONPATH=src python3 -m hybriddnsctl.cli run

compile:
	PYTHONPATH=src python3 -m hybriddnsctl.cli compile

test:
	python3 -m unittest discover -s tests -p "test_*.py" -v

doctor:
	python3 scripts/doctor.py

evidence:
	python3 scripts/collect_evidence.py

clean:
	rm -rf .venv dist build __pycache__
