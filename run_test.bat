@echo off
if "%~1"=="" (
  echo Usage: run_test.bat path\to\module.py
  exit /b 2
)
set MODULE=%~1

set DB_FILE=appdata.db
set CONFIG_DIR=configs
set SECRET_KEY=test_secret_key
set PAYMENT_TOKEN=test_payment_token
set ADMIN_TOKEN=admin123

python tests\test_runner.py %MODULE%
