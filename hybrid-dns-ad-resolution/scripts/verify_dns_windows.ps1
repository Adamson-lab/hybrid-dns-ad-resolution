$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "$PWD\src"
python -m hybriddnsctl.cli validate
python -m hybriddnsctl.cli run
python -m hybriddnsctl.cli compile
python scripts\doctor.py
python -m unittest discover -s tests -p "test_*.py" -v
