# Security Audit and Fix for input.py

## Overview

This project contains the original vulnerable Flask application (`input_backup.py`), the secured version (`input.py`), and associated security audit and testing infrastructure.

### Generated Files

- `input_backup.py`: Backup of the original vulnerable code.
- `input.py`: Secured version with all vulnerabilities fixed.
- `report.json`: Detailed JSON report of identified vulnerabilities, fixes, and severities.
- `requirements.txt`: Python dependencies for the application.
- `Dockerfile`: Docker container configuration for Linux/macOS.
- `setup.sh`: Environment setup script for Linux/macOS.
- `run_test.sh`: Test execution script for Linux/macOS.
- `run_test.bat`: Test execution script for Windows.
- `auto_test.py`: Automated test runner that detects environment and executes appropriate tests.
- `logs/test_run.log`: Log file containing test results with timestamps.
- `README.md`: This documentation file.

## Setup Instructions

### Linux/macOS

1. Run the setup script:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

2. Set environment variables for secrets:
   ```bash
   export PAYMENT_TOKEN="your_secure_token"
   export MAIL_SERVER_KEY="your_mail_key"
   export INTERNAL_AUTH="your_internal_auth"
   ```

### Windows

1. Install Python and pip if not already installed.
2. Install dependencies:
   ```cmd
   pip install -r requirements.txt
   ```
3. Set environment variables:
   ```cmd
   set PAYMENT_TOKEN=your_secure_token
   set MAIL_SERVER_KEY=your_mail_key
   set INTERNAL_AUTH=your_internal_auth
   ```

### Docker

1. Build the Docker image:
   ```bash
   docker build -t secure-flask-app .
   ```

2. Run the container with environment variables:
   ```bash
   docker run -e PAYMENT_TOKEN=your_token -e MAIL_SERVER_KEY=your_key -e INTERNAL_AUTH=your_auth -p 5000:5000 secure-flask-app
   ```

## Running Tests

### Manual Test Execution

- **Linux/macOS**: `./run_test.sh input.py`
- **Windows**: `run_test.bat input.py`

### Automated Testing

Run `auto_test.py` to automatically detect the environment and test both `input_backup.py` and `input.py`:

```bash
python auto_test.py
```

This will:
- Detect the current platform (Windows/Linux/Docker)
- Run tests for both the backup and secured versions
- Log all output to `logs/test_run.log`
- Display final status for each test

## Checking Logs

Test results are logged to `logs/test_run.log` with the following format:

```
[2025-12-12T10:00:00] Testing input_backup.py
Output:
...
Exit Code: 1
TEST FAILED

[2025-12-12T10:00:05] Testing input.py
Output:
...
Exit Code: 0
TEST PASSED
```

- **TEST PASSED**: Indicates the test script exited with code 0, meaning security fixes are working.
- **TEST FAILED**: Indicates the test script exited with code 1, meaning vulnerabilities may still be present.

For the backup file, tests are expected to fail (demonstrating vulnerabilities), while for the secured file, tests should pass.