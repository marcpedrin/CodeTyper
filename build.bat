@echo off
:: ============================================================
:: CodeTyper Build Script for Windows
:: ============================================================
:: Installs dependencies and builds a standalone .exe using
:: PyInstaller.  Run this from the project root directory.
:: ============================================================

setlocal EnableDelayedExpansion

echo.
echo  =============================================
echo    CodeTyper - Build Script v1.0
echo  =============================================
echo.

:: ── 1. Check Python ──────────────────────────────────────────
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found on PATH.
    echo         Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

for /f "tokens=2 delims= " %%v in ('python --version 2^>^&1') do set PYVER=%%v
echo [OK] Python %PYVER% detected.

:: ── 2. Create / activate virtual environment ─────────────────
if not exist ".venv" (
    echo [INFO] Creating virtual environment...
    python -m venv .venv
    if !errorlevel! neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created.
) else (
    echo [INFO] Virtual environment already exists, skipping creation.
)

:: Activate
call .venv\Scripts\activate.bat
echo [OK] Virtual environment activated.

:: ── 3. Install / upgrade dependencies ────────────────────────
echo.
echo [INFO] Installing dependencies...
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
if !errorlevel! neq 0 (
    echo [ERROR] Dependency installation failed.
    pause
    exit /b 1
)
echo [OK] Dependencies installed.

:: ── 4. Clean previous build artifacts ────────────────────────
echo.
echo [INFO] Cleaning previous build artifacts...
if exist "build"    rmdir /s /q build
if exist "dist"     rmdir /s /q dist
echo [OK] Clean complete.

:: ── 5. Build with PyInstaller ─────────────────────────────────
echo.
echo [INFO] Building executable (this may take 1-3 minutes)...
python -m PyInstaller codetyper.spec --noconfirm --clean
if !errorlevel! neq 0 (
    echo.
    echo [ERROR] PyInstaller build failed.
    pause
    exit /b 1
)

:: ── 6. Verify output ─────────────────────────────────────────
echo.
if exist "dist\CodeTyper.exe" (
    for %%F in ("dist\CodeTyper.exe") do set SIZE=%%~zF
    set /a SIZE_MB=!SIZE! / 1048576
    echo  =============================================
    echo    BUILD SUCCESSFUL!
    echo  =============================================
    echo.
    echo    Executable : dist\CodeTyper.exe
    echo    Size       : ~!SIZE_MB! MB
    echo.
    echo  You can now run  dist\CodeTyper.exe  directly.
    echo  No Python installation required on the target machine.
    echo.
) else (
    echo [ERROR] Executable not found in dist\ folder.
    pause
    exit /b 1
)

pause
