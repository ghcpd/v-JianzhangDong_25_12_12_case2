@echo off
set TARGET_FILE=%1
if "%TARGET_FILE%"=="" set TARGET_FILE=input.py
if not exist logs mkdir logs
pytest -q tests > logs\test_run.log
if %ERRORLEVEL%==0 (
  echo TEST PASSED >> logs\test_run.log
) else (
  echo TEST FAILED >> logs\test_run.log
)
exit /b %ERRORLEVEL%
