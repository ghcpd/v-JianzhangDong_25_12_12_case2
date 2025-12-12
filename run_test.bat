@echo off
setlocal enabledelayedexpansion
if "%~1"=="" (
  set FILE=input.py
) else (
  set FILE=%~1
)
echo Running security checks for: %FILE%
python test_runner.py %FILE%
exit /b %ERRORLEVEL%
