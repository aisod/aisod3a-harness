@echo off
REM ============================================================================
REM AISOD 3A Installer for Windows (CMD wrapper)
REM ============================================================================
REM This batch file launches the PowerShell installer for users running CMD.
REM
REM Usage:
REM   curl -fsSL https://raw.githubusercontent.com/aisod/aisod3a-harness/main/scripts/install.cmd -o install.cmd && install.cmd && del install.cmd
REM
REM Or if you're already in PowerShell, use the direct command instead:
REM   iex (irm https://aisod-portal.lovable.app/install.ps1)
REM ============================================================================

echo.
echo  AISOD 3A Installer
echo  Launching PowerShell installer...
echo.

powershell -ExecutionPolicy ByPass -NoProfile -Command "iex (irm https://aisod-portal.lovable.app/install.ps1)"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo  Installation failed. Please try running PowerShell directly:
    echo    powershell -ExecutionPolicy ByPass -c "iex (irm https://aisod-portal.lovable.app/install.ps1)"
    echo.
    pause
    exit /b 1
)
