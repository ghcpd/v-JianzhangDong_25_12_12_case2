#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: run_test.sh path/to/module.py"
  exit 2
fi
MODULE=$1

# prepare env
export DB_FILE="appdata.db"
export CONFIG_DIR="configs"
export SECRET_KEY="test_secret_key"
export PAYMENT_TOKEN="test_payment_token"
export ADMIN_TOKEN="admin123"

python tests/test_runner.py "$MODULE"
