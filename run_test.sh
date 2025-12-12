#!/usr/bin/env bash
set -eo pipefail

FILE="${1:-input.py}"
PYTHON=${PYTHON:-python3}
echo "Running security checks for: $FILE"
$PYTHON test_runner.py "$FILE"
exit $?
