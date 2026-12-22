#!/bin/sh
cd "$(dirname "$0")" && mypy --strict herramienta.py && python3 -m pytest -q test_herramienta.py "$@"
