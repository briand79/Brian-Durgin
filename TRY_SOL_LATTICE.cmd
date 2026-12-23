@echo off
setlocal
if exist "%~dp0RUN_SOL_LATTICE.cmd" goto run
echo Launcher not found. Extract the complete ZIP before running this launcher.
echo Press any key to close this window.
pause >nul
exit /b 1

:run
call "%~dp0RUN_SOL_LATTICE.cmd" --interactive
exit /b %ERRORLEVEL%
