@echo off
setlocal
set "REPO_ROOT=%~dp0..\.."
set "SCRIPT=%REPO_ROOT%\tools\launchers\sol_lattice_omega_prime_launcher.py"
set "RESULT=1"

if not exist "%SCRIPT%" (
    echo Launcher not found. Extract the complete ZIP before running this launcher.
    echo Press any key to close this window.
    pause >nul
    exit /b 1
)

where python.exe >nul 2>&1
if errorlevel 1 goto missing_python
python.exe -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
if errorlevel 1 goto wrong_version
if not "%~1"=="" goto command
python "%~dp0sol_lattice_omega_prime_launcher.py" %*
set "RESULT=%ERRORLEVEL%"
goto finish

:command
python "%~dp0sol_lattice_omega_prime_launcher.py" %*
exit /b %ERRORLEVEL%

:missing_python
echo Python was not found. Install Python 3.12 or newer, then try again.
set "RESULT=1"
goto finish

:wrong_version
echo Python 3.12 or newer is required. Check the Python installation and try again.
set "RESULT=1"

:finish
echo.
echo Press any key to close this window.
pause >nul
exit /b %RESULT%
