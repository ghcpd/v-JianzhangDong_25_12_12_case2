#!/usr/bin/env bash
set -euo pipefail

echo "Creating Python virtual environment and installing dependencies..."
python3 -m venv .venv || python -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Creating directories for configs and exports..."
mkdir -p configs exports logs

cat > configs/sample.yaml <<'YAML'
app:
  name: sample
  enabled: true
YAML

echo "Setup complete. To activate the virtualenv: source .venv/bin/activate"
