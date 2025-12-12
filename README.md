# Security audit and remediation for input.py

Overview
- input_backup.py: Backup of the original, vulnerable source file.
- input.py: Hardened and fixed implementation.
- report.json: Structured findings, descriptions, severities, and secure code snippets.
- test_runner.py: Lightweight static + safe dynamic security checks for a target file.
- run_test.sh / run_test.bat: Platform wrappers to execute test_runner.py.
- auto_test.py: Automatically detects environment and runs tests for both input_backup.py and input.py and writes logs to logs/test_run.log.
- requirements.txt: Python package requirements to reproduce the environment.
- Dockerfile: Containerized environment for reproducing the project.
- setup.sh: Convenience script to create a virtualenv and install dependencies and create sample config.

Purpose

This repository contains a patched version of input.py that fixes several security issues found in the original file, plus artifacts to reproduce and validate the fixes.

Quick start

1) Linux / macOS

 - Create a virtual environment and install dependencies:
   ./setup.sh

 - Optionally set environment variables (recommended for production-like runs):
   export PAYMENT_TOKEN="<your_token>"
   export MAIL_SERVER_KEY="<your_key>"
   export INTERNAL_AUTH="<your_internal_secret>"
   export API_KEY="<api_key_for_endpoints>"

 - Run tests for the fixed file:
   ./run_test.sh input.py

 - Run tests for the original backup (expected to report vulnerabilities):
   ./run_test.sh input_backup.py

 - Run the automatic tester (runs both and writes logs):
   python3 auto_test.py

2) Windows

 - Install required packages listed in requirements.txt (e.g., pip install -r requirements.txt)
 - Run the test wrapper for a target file:
   run_test.bat input.py

 - Run the automatic tester:
   python auto_test.py

3) Docker

 - Build image:
   docker build -t input-sec-fix .

 - Run container:
   docker run --rm -it input-sec-fix python3 auto_test.py

Files and their purpose

- input_backup.py — Exact copy of the original, vulnerable source file. Do not deploy this.
- input.py — Hardened source with fixes for SQL injection, command injection, SSRF, hardcoded secrets, weak hashing, path traversal, and authentication.
- report.json — Detailed audit report in JSON format with vulnerabilities, severities, affected lines, fix explanations, and secure snippets.
- test_runner.py — Runs quick, safe checks (static and dynamic) to verify vulnerabilities are present or mitigated.
- run_test.sh / run_test.bat — Platform-specific wrappers to run test_runner.py.
- auto_test.py — Orchestrates running tests for both input_backup.py and input.py and writes logs to logs/test_run.log.
- requirements.txt — Python dependencies for reproducing the environment.
- Dockerfile — A minimal container to run the project.
- setup.sh — Helper script to create a virtualenv and install dependencies, and prepare sample config.

Interpreting test results and logs

- logs/test_run.log will contain timestamped runs, the stdout/stderr of each test, their exit codes, and a final line either `TEST PASSED` or `TEST FAILED`.
- Expected behavior of the supplied tests:
  - input_backup.py: the test runner should detect vulnerabilities and exit non-zero.
  - input.py: the test runner should find no issues and exit zero.
  - auto_test.py returns success (exit code 0) and writes `TEST PASSED` only when input_backup.py fails the checks and input.py passes the checks.

Notes and security guidance

- Secrets are no longer stored in code. For production, set PAYMENT_TOKEN, MAIL_SERVER_KEY, INTERNAL_AUTH, and API_KEY as environment variables or use a secrets manager.
- The fixes are conservative and aim to demonstrate secure patterns: parameterized SQL, safe archive creation, URL validation, filename sanitization, and endpoint authentication.
- Review ALLOWED_NOTIFY_HOSTS and API_KEY before deploying to production.
