#!/usr/bin/env bash
set -e
TARGET=${1:-input.py}
export TARGET_FILE=$TARGET
mkdir -p logs
pytest -q tests | tee -a logs/test_run.log
