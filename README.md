# Security Audit Report for Flask Application

## Overview

This directory contains a comprehensive security audit of a Flask-based web application with identified vulnerabilities and their fixes. The audit includes vulnerability analysis, remediation code, test scripts, and documentation for environment setup and validation.

### Generated Files and Purpose

| File | Purpose |
|------|---------|
| **input_backup.py** | Original vulnerable version (preserved for comparison) |
| **input.py** | Secured version with all vulnerabilities fixed |
| **report.json** | Detailed vulnerability report in JSON format |
| **requirements.txt** | Python dependencies for both versions |
| **setup.sh** | Environment setup script for Linux/macOS |
| **Dockerfile** | Docker configuration for containerized testing |
| **run_test.sh** | Test script for Linux/macOS environments |
| **run_test.bat** | Test script for Windows environments |
| **auto_test.py** | Automatic test runner with environment detection |
| **README.md** | This documentation file |
| **logs/test_run.log** | Test execution logs with timestamps |

## Vulnerabilities Identified

The audit identified **8 major vulnerabilities** with varying severity levels:

### Critical Severity (3)
1. **Hardcoded Secrets** (Lines 14-16) - API tokens exposed in source code
2. **SQL Injection** (Line 23) - Unsanitized user input in database queries
3. **OS Command Injection** (Line 41) - Shell command execution with user input

### High Severity (5)
4. **Path Traversal** (Line 37) - Arbitrary file access via path manipulation
5. **Weak Cryptographic Hash** (Line 20) - MD5 used for authentication
6. **Debug Mode Enabled** (Line 47) - Production deployment with Flask debug enabled
7. **Missing Input Validation** (Multiple) - Insufficient validation across endpoints
8. **Unsafe Network Requests** (Lines 32, 36) - Missing timeout and improper error handling

## Key Security Improvements

### 1. Secrets Management
**Before:**
```python
PAYMENT_TOKEN = "tok_production_998877"
INTERNAL_AUTH = "admin_internal_5566"
```

**After:**
```python
PAYMENT_TOKEN = os.getenv("PAYMENT_TOKEN")
if not PAYMENT_TOKEN:
    raise ValueError("Missing required environment variables")
```

### 2. SQL Injection Prevention
**Before:**
```python
q = "SELECT id,name,balance FROM profiles WHERE id = '%s'" % uid
c.execute(q)
```

**After:**
```python
if not re.match(r"^[a-zA-Z0-9_-]+$", uid):
    return []
q = "SELECT id,name,balance FROM profiles WHERE id = ?"
c.execute(q, (uid,))
```

### 3. Command Injection Prevention
**Before:**
```python
cmd = f"zip {name}.zip {DB_FILE}"
subprocess.Popen(cmd, shell=True)
```

**After:**
```python
if not re.match(r"^[a-zA-Z0-9_-]+$", name):
    raise ValueError("Invalid export name")
cmd = ["zip", f"{name}.zip", DB_FILE]
subprocess.run(cmd, check=True, capture_output=True, timeout=30)
```

### 4. Enhanced Error Handling and Logging
- Added comprehensive try-catch blocks in all endpoints
- Implemented proper logging framework instead of print statements
- Added specific HTTP status codes for different error conditions

### 5. Input Validation
- Added regex validation for user inputs
- Implemented type checking and length limits
- Added parameter presence validation

## Environment Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- git (optional)

### Linux/macOS Setup

#### Option 1: Automatic Setup
```bash
chmod +x setup.sh
./setup.sh
source venv/bin/activate
```

#### Option 2: Manual Setup
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
mkdir -p config logs

# Create environment file
cat > .env << 'EOF'
PAYMENT_TOKEN=your_payment_token_here
MAIL_SERVER_KEY=your_mail_server_key_here
INTERNAL_AUTH=your_internal_auth_key_here
FLASK_DEBUG=false
EOF
```

### Windows Setup

```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
mkdir config
mkdir logs

# Create environment file (.env)
# Manually create .env file with environment variables
```

### Docker Setup

```bash
# Build Docker image
docker build -t flask-security-audit .

# Run Docker container
docker run -it flask-security-audit /bin/bash

# Inside container, run tests
./run_test.sh
```

## Running Tests

### Manual Test Execution

#### Linux/macOS
```bash
# Activate virtual environment
source venv/bin/activate

# Run tests
./run_test.sh
```

#### Windows
```cmd
# Activate virtual environment
venv\Scripts\activate

# Run tests
run_test.bat
```

#### Docker
```bash
docker run -it flask-security-audit ./run_test.sh
```

### Automatic Test Execution with auto_test.py

The `auto_test.py` script automatically detects your environment and runs appropriate tests:

```bash
# Linux/macOS
python3 auto_test.py

# Windows
python auto_test.py

# Docker
python auto_test.py
```

**What auto_test.py does:**
1. Detects current platform (Windows, Linux, macOS, or Docker)
2. Validates Python syntax for both files
3. Checks for known vulnerabilities
4. Runs platform-specific test script (run_test.sh or run_test.bat)
5. Logs all results with timestamps
6. Generates test report

### Test Script Outputs

The test scripts verify:
- ✓ Python syntax correctness
- ✓ Module import availability
- ✓ Absence of hardcoded secrets in input.py
- ✓ Presence of hardcoded secrets in input_backup.py
- ✓ SQL injection vulnerability detection in backup
- ✓ Parametrized queries in secure version
- ✓ Command injection vulnerability in backup
- ✓ Safe subprocess usage in secure version
- ✓ Debug mode configuration
- ✓ Cryptographic hash strength
- ✓ Input validation implementation
- ✓ Error handling implementation
- ✓ Proper logging framework

## Checking Logs

### Log File Location
```
logs/test_run.log
```

### Log File Format
Each log entry includes:
- Timestamp: `[YYYY-MM-DD HH:MM:SS]`
- Log Level: `[INFO]`, `[ERROR]`, `[SUCCESS]`, `[WARNING]`, etc.
- Message: Descriptive test result

### Example Log Output
```
[2025-12-12 10:30:45] [INFO] ================================================== ========
[2025-12-12 10:30:45] [INFO] Security Audit Test Suite Started
[2025-12-12 10:30:45] [INFO] Platform: Windows
[2025-12-12 10:30:45] [INFO] Python: 3.11.4
[2025-12-12 10:30:45] [INFO] ==================================================== ======
[2025-12-12 10:30:46] [INFO] >>> Testing input_backup.py (Vulnerable Version)
[2025-12-12 10:30:46] [INFO] File: input_backup.py
[2025-12-12 10:30:46] [INFO]   [1/3] Checking Python syntax...
[2025-12-12 10:30:47] [INFO]   ✓ Syntax check passed
...
[2025-12-12 10:31:15] [SUCCESS] TEST PASSED
```

### Interpreting Test Results

#### TEST PASSED
- All security checks passed
- Both input_backup.py and input.py are correctly identified
- No unexpected vulnerabilities in secured version
- No missing vulnerabilities in backup version
- Platform-specific tests executed successfully

#### TEST FAILED
- Check log file for specific failure details
- Common issues:
  - Missing environment variables
  - Python version compatibility
  - Missing required packages
  - Unexpected code modifications

### Checking for Specific Issues

To check for specific vulnerability fixes:

```bash
# Check if hardcoded secrets are absent
grep -i "tok_production\|mail_srv_key\|admin_internal" input.py

# Should return no results (file is secure)
# If it returns results, the file still has hardcoded secrets

# Check for SQL injection protection
grep "WHERE.*?" input.py

# Should show parameterized queries like:
# q = "SELECT id,name,balance FROM profiles WHERE id = ?"

# Check for safe subprocess usage
grep "subprocess" input.py

# Should show subprocess.run() without shell=True
```

## Vulnerability Report Details

For comprehensive details about each vulnerability, see **report.json**:

```json
{
  "summary": {
    "total_vulnerabilities": 8,
    "critical": 3,
    "high": 5
  },
  "details": [
    {
      "id": 1,
      "vulnerability_type": "Hardcoded Secrets",
      "severity": "Critical",
      "description": "...",
      "fix_explanation": "...",
      "secure_code_snippet": "..."
    }
    ...
  ]
}
```

Each vulnerability entry includes:
- **id**: Unique identifier
- **file**: Affected file name
- **line_numbers**: Lines with the vulnerability
- **vulnerability_type**: Category of vulnerability
- **severity**: Critical, High, Medium, or Low
- **description**: What the vulnerability is and why it's dangerous
- **fix_explanation**: How it was fixed and why the fix is secure
- **secure_code_snippet**: Code example of the fix

## Security Best Practices Applied

1. **Secrets Management**: Use environment variables for sensitive data
2. **Input Validation**: Validate all user inputs before processing
3. **Parameterized Queries**: Use prepared statements to prevent SQL injection
4. **Safe Command Execution**: Avoid shell=True in subprocess calls
5. **Path Validation**: Prevent directory traversal attacks
6. **Strong Cryptography**: Use SHA-256/HMAC instead of MD5
7. **Proper Error Handling**: Catch specific exceptions and log appropriately
8. **Logging Framework**: Use logging module instead of print()
9. **Environment-based Configuration**: Debug mode and other settings from environment
10. **Network Timeouts**: Set timeouts on HTTP requests
11. **Input Sanitization**: Whitelist validation with regex patterns
12. **Status Codes**: Use appropriate HTTP status codes for errors

## Comparing Versions

To compare the vulnerable and secure versions:

```bash
# Linux/macOS
diff input_backup.py input.py

# Windows
fc input_backup.py input.py

# Or use any diff tool
```

## Deployment Recommendations

1. **Environment Variables**: Set all required environment variables before deployment
2. **Debug Mode**: Ensure FLASK_DEBUG is not set to 'true' in production
3. **HTTPS**: Use HTTPS for all production deployments
4. **Database**: Use parameterized queries for all database operations
5. **Secrets Storage**: Use proper secrets management (AWS Secrets Manager, HashiCorp Vault, etc.)
6. **Monitoring**: Implement proper logging and monitoring
7. **Testing**: Run security tests regularly
8. **Updates**: Keep dependencies updated

## Troubleshooting

### Issue: "Missing required environment variables"
**Solution**: Set environment variables before running:
```bash
export PAYMENT_TOKEN="your_token"
export MAIL_SERVER_KEY="your_key"
export INTERNAL_AUTH="your_auth"
python3 auto_test.py
```

### Issue: "No module named 'flask'"
**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

### Issue: "Permission denied: './run_test.sh'"
**Solution**: Make script executable:
```bash
chmod +x run_test.sh
./run_test.sh
```

### Issue: Tests timeout
**Solution**: Increase timeout or check system resources
```bash
# Manually run tests with longer timeout
python3 auto_test.py
```

## Support and Questions

For questions about specific vulnerabilities, see the detailed explanations in:
1. **report.json** - Complete vulnerability analysis
2. **input.py** - Inline comments in the secured version
3. **run_test.sh** / **run_test.bat** - Test implementation details

## Version History

- **v1.0** (2025-12-12): Initial security audit and fixes
  - 8 vulnerabilities identified and fixed
  - Comprehensive test suite created
  - Full documentation provided

---

**Last Updated**: 2025-12-12
**Audit Status**: Complete
**Security Level**: Enhanced
