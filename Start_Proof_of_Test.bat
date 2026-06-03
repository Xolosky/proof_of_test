@echo off
cd /d C:\ZFILES\Proof_of_test\Program
where python >nul 2>nul
if %errorlevel%==0 (
    python -m app.main
) else (
    py -3 -m app.main
    if errorlevel 1 (
        echo.
        echo Python 3 was not found. Install Python 3.10+ and then run:
        echo py -3 -m pip install -r requirements.txt
        echo.
    )
)
if errorlevel 1 pause
