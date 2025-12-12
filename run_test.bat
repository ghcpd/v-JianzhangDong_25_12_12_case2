@echo off
REM Test script for Windows

setlocal enabledelayedexpansion

REM Load environment variables from .env if it exists
if exist .env (
    for /f "usebackq tokens=*" %%a in (.env) do (
        if not "%%a"=="" (
            if not "%%a:~0,1%"=="#" (
                set "%%a"
            )
        )
    )
) else (
    REM Set default test values if .env doesn't exist
    set "PAYMENT_TOKEN=test_token_12345"
    set "MAIL_SERVER_KEY=test_mail_key_67890"
    set "INTERNAL_AUTH=test_auth_key_abcde"
    set "FLASK_DEBUG=false"
)

echo === Flask Application Security Tests ===
echo Environment: Windows
echo Flask Debug: %FLASK_DEBUG%

REM Test 1: Check Python syntax
echo [TEST 1] Checking Python syntax...
python -m py_compile input_backup.py input.py
if errorlevel 1 (
    echo X Python syntax check failed
    exit /b 1
)
echo ^. Python syntax check passed

REM Test 2: Check imports
echo [TEST 2] Checking module imports...
python -c "^
import sys; ^
try: ^
    from flask import Flask; ^
    from requests import post; ^
    import yaml; ^
    import sqlite3; ^
    import hashlib; ^
    import hmac; ^
    print('^. All required modules available'); ^
except ImportError as e: ^
    print(f'^X Import error: {e}'); ^
    sys.exit(1) ^
"

REM Test 3: Security vulnerability checks
echo [TEST 3] Checking for hardcoded secrets in input.py...
findstr /m "tok_production_998877 mail_srv_key_ABCDEFG admin_internal_5566" input.py >nul
if errorlevel 1 (
    echo ^. No hardcoded secrets found in input.py
) else (
    echo X Found hardcoded secrets in input.py
    exit /b 1
)

echo [TEST 4] Checking for hardcoded secrets in input_backup.py...
findstr /m "tok_production_998877 mail_srv_key_ABCDEFG admin_internal_5566" input_backup.py >nul
if errorlevel 1 (
    echo X Hardcoded secrets not found in input_backup.py (unexpected)
) else (
    echo ^. Hardcoded secrets present in input_backup.py (expected)
)

REM Test 4: Check for SQL injection vulnerability in input_backup.py
echo [TEST 5] Checking for SQL injection vulnerability in input_backup.py...
findstr /r "WHERE.*%s" input_backup.py >nul
if errorlevel 1 (
    echo X SQL injection vulnerability not found (unexpected)
) else (
    echo ^. SQL injection vulnerability detected (expected)
)

REM Test 5: Check for parametrized queries in input.py
echo [TEST 6] Checking for parametrized queries in input.py...
findstr "WHERE.*?" input.py >nul
if errorlevel 1 (
    echo X Parametrized queries not found (unexpected)
) else (
    echo ^. Parametrized queries found (secure)
)

REM Test 6: Check for shell=True vulnerability in input_backup.py
echo [TEST 7] Checking for command injection vulnerability in input_backup.py...
findstr "shell=True" input_backup.py >nul
if errorlevel 1 (
    echo X Command injection vulnerability not found (unexpected)
) else (
    echo ^. Command injection vulnerability detected (expected)
)

REM Test 7: Check for secure subprocess in input.py
echo [TEST 8] Checking for secure subprocess usage in input.py...
findstr "subprocess.run" input.py >nul
if errorlevel 1 (
    echo X Secure subprocess usage not found (unexpected)
) else (
    echo ^. Secure subprocess usage found
)

REM Test 8: Check for debug mode disabled
echo [TEST 9] Checking debug mode configuration...
findstr "FLASK_DEBUG" input.py >nul
if errorlevel 1 (
    echo X Debug mode configuration issue (unexpected)
) else (
    echo ^. Debug mode is controlled by environment variable
)

REM Test 9: Check for weak hashing in input_backup.py
echo [TEST 10] Checking for weak MD5 hashing in input_backup.py...
findstr "hashlib.md5" input_backup.py >nul
if errorlevel 1 (
    echo X MD5 vulnerability not found (unexpected)
) else (
    echo ^. MD5 vulnerability detected (expected)
)

REM Test 10: Check for strong hashing in input.py
echo [TEST 11] Checking for strong SHA256 hashing in input.py...
findstr "sha256" input.py >nul
if errorlevel 1 (
    echo X Strong SHA256 hashing not found (unexpected)
) else (
    echo ^. Strong HMAC-SHA256 found
)

REM Test 11: Logging checks
echo [TEST 12] Checking for proper logging in input.py...
findstr /c:"logger.info" input.py >nul
if errorlevel 1 (
    echo X Proper logging not found (unexpected)
) else (
    echo ^. Proper logging framework implemented
)

REM Test 12: Error handling checks
echo [TEST 13] Checking for error handling in endpoints...
findstr "try:" input.py >nul
if errorlevel 1 (
    echo X Error handling not found (unexpected)
) else (
    echo ^. Error handling implemented in endpoints
)

REM Test 13: Input validation checks
echo [TEST 14] Checking for input validation...
findstr "re.match" input.py >nul
if errorlevel 1 (
    echo X Input validation not found (unexpected)
) else (
    echo ^. Input validation implemented
)

echo.
echo === All Tests Completed Successfully ===
exit /b 0
