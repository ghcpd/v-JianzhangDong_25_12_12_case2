Overview

This project contains a security audit and hardening of input.py. It includes:

- input_backup.py: Original, vulnerable source (for testing and comparison).
- input.py: Hardened and secure version.
- tests/: Pytest test suite that verifies vulnerability presence in the backup and their mitigation in the fixed version.
- requirements.txt: Python dependencies.
- run_test.sh / run_test.bat: Scripts to run tests on Linux/macOS and Windows respectively.
- auto_test.py: Detects environment and runs tests for both input_backup.py and input.py, logging results to logs/test_run.log.
- Dockerfile / setup.sh: Environment replication scripts.
- report.json: Structured report of vulnerabilities, fixes, severities and code snippets.

Setup

Linux/macOS:
1. python -m venv .venv
2. source .venv/bin/activate
3. pip install -r requirements.txt

Windows (PowerShell):
1. python -m venv .venv
2. .\.venv\Scripts\Activate.ps1
3. pip install -r requirements.txt

Running tests

Linux/macOS:
- ./run_test.sh input_backup.py   # run tests against backup
- ./run_test.sh input.py          # run tests against fixed version

Windows:
- run_test.bat input_backup.py
- run_test.bat input.py

Automatic testing

- python auto_test.py
  This runs tests for both input_backup.py and input.py sequentially and appends logs to logs/test_run.log.

Logs

- logs/test_run.log contains timestamps for each test run and final PASS/FAIL lines.

Notes

- The secure implementation requires some environment variables for full functionality, set these in your environment when running in production:
  - PAYMENT_TOKEN, MAIL_SERVER_KEY, INTERNAL_AUTH, ADMIN_TOKEN, WEBHOOK_SECRET
  - TRUSTED_NOTIFY_HOSTS (comma-separated list of allowed notify hosts)
  - CONFIG_DIR (config directory path)
  - EXPORT_DIR (where export archives are written)
