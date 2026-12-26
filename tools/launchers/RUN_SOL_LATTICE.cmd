@echo off
setlocal
set "REPO_ROOT=%~dp0..\.."
set "SCRIPT=%REPO_ROOT%\sol-lattice\sol_ai_lattice-2026-12-20\sol_lattice_demo.py"
set "RESULT=1"
set "MODE="

echo Sol Lattice tools. Simulations do not control hardware.
echo.
if "%~1"=="" goto start
if "%~1"=="--interactive" goto interactive
if "%~1"=="--visual" goto visual
if "%~1"=="--workbench" goto workbench
if "%~1"=="--browse" goto browse
echo Unrecognized launcher option.
goto finish

:browse
set "SCRIPT=%~dp0browse_sol_lattice.py"
goto start

:visual
set "SCRIPT=%REPO_ROOT%\sol-lattice\sol_ai_lattice-2026-12-20\sol_lattice_visual.py"
goto start

:workbench
set "SCRIPT=%REPO_ROOT%\sol-lattice\sol_ai_lattice-2026-12-20\simulation_workbench.py"
goto start

:interactive
set "MODE=--interactive"

:start
if not exist "%SCRIPT%" (
    echo Simulation file not found. Extract the complete ZIP before running this launcher.
    goto finish
)

where py.exe >nul 2>&1
if not errorlevel 1 goto use_py
goto try_python

:use_py
py.exe -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
if errorlevel 1 goto try_python
py.exe -3 "%SCRIPT%" %MODE%
set "RESULT=%ERRORLEVEL%"
goto finish

:try_python
where python.exe >nul 2>&1
if not errorlevel 1 goto use_python
echo Python was not found. Install Python 3.12 or newer, then try again.
goto finish

:use_python
python.exe -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
if errorlevel 1 goto wrong_version
python.exe "%SCRIPT%" %MODE%
set "RESULT=%ERRORLEVEL%"
goto finish

:wrong_version
echo Python 3.12 or newer is required. Check the Python installation and try again.

:finish
echo.
if not "%RESULT%"=="0" echo The simulation did not finish successfully. Read the message above.
echo Press any key to close this window.
pause >nul
exit /b %RESULT%
