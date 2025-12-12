# Secureed Flask App Audit and Tests

Overview:
- `input.py`: Secured application with fixes applied (no hard-coded secrets, SQL parameterization, safe zip, URL validation, admin auth, etc.)
- `input_backup.py`: Original, unmodified version backed up before changes.
- `tests/test_runner.py`: Python script that runs a set of security tests against a given module file.
- `run_test.sh` / `run_test.bat`: Wrapper scripts to run `tests/test_runner.py` - accept module path as parameter.
- `auto_test.py`: Detects OS and runs tests for both `input_backup.py` and `input.py`, saving logs into `logs/test_run.log` (includes timestamps and final status line).
- `report.json`: Structured JSON report listing vulnerabilities found, severity, and fixes.
- `requirements.txt`: Python dependencies (Flask, requests, PyYAML).
- `Dockerfile`: Example Dockerfile to run the app in a container.
- `setup.sh`: Convenience script to prepare a dev environment and create a sample DB and config.

Setup:
1. Run `./setup.sh` (on Linux/macOS) to create a virtual environment, install dependencies, and create a sample database and config file.
2. On Windows, manually create a virtual environment and install requirements: `python -m venv venv && venv\\Scripts\\activate && pip install -r requirements.txt`.

Running tests:
- Linux/macOS: `./run_test.sh input.py` or `./run_test.sh input_backup.py`
- Windows: `run_test.bat input.py` or `run_test.bat input_backup.py`
- Run all automatically: `python auto_test.py` (auto_test.py runs both tests and logs results to `logs/test_run.log`).

Logs and interpreting results:
- Each run writes entries with ISO8601 timestamps into `logs/test_run.log`.
- Each module run includes stdout/stderr and a summary line: `TEST PASSED` or `TEST FAILED`.

Notes:
- Ensure environment variables are set in your shell for secure operation: `SECRET_KEY`, `PAYMENT_TOKEN`, `ADMIN_TOKEN`, and `ALLOWED_NOTIFY_HOSTS`.
- The tests are heuristic and detect common vulnerabilities such as SQL injection, insecure hashing algorithms, path traversal, and unsafe subprocess usage.
