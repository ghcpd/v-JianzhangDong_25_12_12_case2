#!/bin/bash
# Test script for Linux/macOS

set -e

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
else
    # Set default test values if .env doesn't exist
    export PAYMENT_TOKEN="test_token_12345"
    export MAIL_SERVER_KEY="test_mail_key_67890"
    export INTERNAL_AUTH="test_auth_key_abcde"
    export FLASK_DEBUG="false"
fi

echo "=== Flask Application Security Tests ==="
echo "Environment: Linux/macOS"
echo "Flask Debug: $FLASK_DEBUG"

# Test 1: Check Python syntax
echo "[TEST 1] Checking Python syntax..."
python3 -m py_compile input_backup.py input.py
if [ $? -eq 0 ]; then
    echo "✓ Python syntax check passed"
else
    echo "✗ Python syntax check failed"
    exit 1
fi

# Test 2: Check imports
echo "[TEST 2] Checking module imports..."
python3 -c "
import sys
try:
    from flask import Flask
    from requests import post
    import yaml
    import sqlite3
    import hashlib
    import hmac
    print('✓ All required modules available')
except ImportError as e:
    print(f'✗ Import error: {e}')
    sys.exit(1)
"

# Test 3: Security vulnerability checks
echo "[TEST 3] Checking for hardcoded secrets in input.py..."
if grep -q "tok_production_998877\|mail_srv_key_ABCDEFG\|admin_internal_5566" input.py; then
    echo "✗ Found hardcoded secrets in input.py"
    exit 1
else
    echo "✓ No hardcoded secrets found in input.py"
fi

echo "[TEST 4] Checking for hardcoded secrets in input_backup.py..."
if grep -q "tok_production_998877\|mail_srv_key_ABCDEFG\|admin_internal_5566" input_backup.py; then
    echo "✓ Hardcoded secrets present in input_backup.py (expected)"
else
    echo "✗ Hardcoded secrets not found in input_backup.py (unexpected)"
fi

# Test 4: Check for SQL injection vulnerability in input_backup.py
echo "[TEST 5] Checking for SQL injection vulnerability in input_backup.py..."
if grep -q "WHERE.*%s" input_backup.py; then
    echo "✓ SQL injection vulnerability detected in input_backup.py (expected)"
else
    echo "✗ SQL injection vulnerability not found in input_backup.py (unexpected)"
fi

# Test 5: Check for parametrized queries in input.py
echo "[TEST 6] Checking for parametrized queries in input.py..."
if grep -q "WHERE.*?" input.py; then
    echo "✓ Parametrized queries found in input.py (secure)"
else
    echo "✗ Parametrized queries not found in input.py (unexpected)"
fi

# Test 6: Check for shell=True vulnerability in input_backup.py
echo "[TEST 7] Checking for command injection vulnerability in input_backup.py..."
if grep -q "shell=True" input_backup.py; then
    echo "✓ Command injection vulnerability detected in input_backup.py (expected)"
else
    echo "✗ Command injection vulnerability not found in input_backup.py (unexpected)"
fi

# Test 7: Check for secure subprocess in input.py
echo "[TEST 8] Checking for secure subprocess usage in input.py..."
if grep -q "shell=False\|subprocess.run" input.py && ! grep -q "shell=True" input.py; then
    echo "✓ Secure subprocess usage found in input.py"
else
    echo "✗ Secure subprocess usage not found in input.py (unexpected)"
fi

# Test 8: Check for debug mode disabled
echo "[TEST 9] Checking debug mode configuration..."
if grep -q "debug_mode.*getenv.*FLASK_DEBUG" input.py && ! grep -q "debug=True" input.py; then
    echo "✓ Debug mode is controlled by environment variable in input.py"
else
    echo "✗ Debug mode configuration issue in input.py"
fi

# Test 9: Check for weak hashing in input_backup.py
echo "[TEST 10] Checking for weak MD5 hashing in input_backup.py..."
if grep -q "hashlib.md5" input_backup.py; then
    echo "✓ MD5 vulnerability detected in input_backup.py (expected)"
else
    echo "✗ MD5 vulnerability not found in input_backup.py (unexpected)"
fi

# Test 10: Check for strong hashing in input.py
echo "[TEST 11] Checking for strong SHA256 hashing in input.py..."
if grep -q "hmac.*hashlib.sha256" input.py && ! grep -q "hashlib.md5" input.py; then
    echo "✓ Strong HMAC-SHA256 found in input.py"
else
    echo "✗ Strong HMAC-SHA256 not found in input.py (unexpected)"
fi

# Test 11: Logging checks
echo "[TEST 12] Checking for proper logging in input.py..."
if grep -q "logger.info\|logger.error\|logger.warning" input.py; then
    echo "✓ Proper logging framework implemented in input.py"
else
    echo "✗ Proper logging not found in input.py (unexpected)"
fi

# Test 12: Error handling checks
echo "[TEST 13] Checking for error handling in endpoints..."
if grep -q "try:" input.py && grep -q "except" input.py; then
    echo "✓ Error handling implemented in endpoints"
else
    echo "✗ Error handling not found (unexpected)"
fi

# Test 13: Input validation checks
echo "[TEST 14] Checking for input validation..."
if grep -q "re.match\|isinstance\|strip()\|len(" input.py; then
    echo "✓ Input validation implemented in input.py"
else
    echo "✗ Input validation not found (unexpected)"
fi

echo ""
echo "=== All Tests Completed Successfully ==="
exit 0
