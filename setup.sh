#!/usr/bin/env bash
set -euo pipefail

python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create example config dir and DB
mkdir -p configs
cat > configs/test.yml <<EOF
setting: value
EOF

python - <<'PY'
import sqlite3
conn = sqlite3.connect('appdata.db')
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS profiles (id TEXT PRIMARY KEY, name TEXT, balance REAL)')
c.execute("INSERT OR REPLACE INTO profiles (id,name,balance) VALUES ('1','Alice',100)")
c.execute("INSERT OR REPLACE INTO profiles (id,name,balance) VALUES ('2','Bob',50)")
conn.commit()
conn.close()
PY

echo "Setup complete" 
