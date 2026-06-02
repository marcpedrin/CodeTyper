@echo off
:: Quick launcher — runs CodeTyper directly from source (no build needed)
:: Useful for development and testing.

setlocal

echo  Starting CodeTyper from source...
echo  Close this window to stop the application.
echo.

:: Try virtual environment first
if exist ".venv\Scripts\python.exe" (
    .venv\Scripts\python.exe codetyper.py
) else (
    python codetyper.py
)

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Application exited with error code %errorlevel%.
    echo         Run  pip install -r requirements.txt  first.
    pause
)
