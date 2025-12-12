@echo off

set FILE=%1
if "%FILE%"=="" (
    echo Usage: %0 ^<file.py^>
    exit /b 1
)

REM Test script for input.py on Windows
REM Assumes app is running on localhost:5000

REM Start the app in background
start /B D:/vscoderprojects/v-JianzhangDong_25_12_12_case2/grok-fast/v-JianzhangDong_25_12_10_case2/.venv/Scripts/python.exe %FILE%
set APP_PID=%!

REM Wait
timeout /t 5 /nobreak > nul

REM Run tests
set FAIL_COUNT=0

REM Test auth
powershell -Command "& { try { $response = Invoke-WebRequest -Uri 'http://localhost:5000/auth' -Method POST -Body '{\"username\":\"test\"}' -ContentType 'application/json' -UseBasicParsing -Proxy $null -TimeoutSec 10; Write-Host 'PASS: auth'; } catch { Write-Host 'FAIL: auth'; exit 1 } }" || set /a FAIL_COUNT+=1

REM Test profile with invalid uid
powershell -Command "& { try { $response = Invoke-WebRequest -Uri 'http://localhost:5000/profile?id=invalid' -Method GET -UseBasicParsing -Proxy $null -TimeoutSec 10; if ($response.StatusCode -eq 200) { Write-Host 'PASS: profile invalid'; } else { Write-Host 'FAIL: profile invalid'; exit 1 } } catch { Write-Host 'FAIL: profile invalid'; exit 1 } }" || set /a FAIL_COUNT+=1

REM Test transfer with invalid payload
powershell -Command "& { try { $response = Invoke-WebRequest -Uri 'http://localhost:5000/transfer' -Method POST -Body '{\"target\":\"test\",\"amount\":\"notnumber\"}' -ContentType 'application/json' -UseBasicParsing -Proxy $null -TimeoutSec 10; Write-Host 'PASS: transfer invalid'; } catch { Write-Host 'FAIL: transfer invalid'; exit 1 } }" || set /a FAIL_COUNT+=1

REM Test config with invalid path
powershell -Command "& { $body = '{\"file\":\"../../../etc/passwd\"}'; try { $response = Invoke-WebRequest -Uri 'http://localhost:5000/config' -Method POST -Body $body -ContentType 'application/json' -UseBasicParsing -Proxy $null -TimeoutSec 10; if ($response.Content -like '*Invalid file path*') { Write-Host 'PASS: config invalid path'; } else { Write-Host 'FAIL: config invalid path'; exit 1 } } catch { Write-Host 'FAIL: config invalid path'; exit 1 } }" || set /a FAIL_COUNT+=1

REM Test export with invalid name
echo Test export
powershell -Command "& { try { $response = Invoke-WebRequest -Uri 'http://localhost:5000/export?name=invalid-name' -Method GET -UseBasicParsing -Proxy $null -TimeoutSec 10; if ($response.StatusCode -eq 400) { Write-Host 'PASS: export invalid'; } else { Write-Host 'FAIL: export invalid'; exit 1 } } catch { Write-Host 'FAIL: export invalid'; exit 1 } }" || set /a FAIL_COUNT+=1

REM Kill app
taskkill /IM python.exe /F > nul 2>&1

if %FAIL_COUNT% equ 0 (
    echo TEST PASSED
    exit /b 0
) else (
    echo TEST FAILED
    exit /b 1
)