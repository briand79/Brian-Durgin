@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "KIT_DIR=%~dp0"
set "BITSTREAM=%KIT_DIR%bitstream\galactus255_hardened_v2_ecp5_85f.bit"
set "EXPECTED_SHA256=2b8cb2b1f1105ad80770d590807400f9917db6f920273f776bd16396ea228f35"
set "BOARD=ecp5_evn"
set "CABLE="
set "TARGET=sram"
set "DRY_RUN=0"
set "LOADER=openFPGALoader.exe"

:parse
if "%~1"=="" goto parsed
if /I "%~1"=="--dry-run" (
  set "DRY_RUN=1"
  shift
  goto parse
)
if /I "%~1"=="--board" (
  set "BOARD=%~2"
  shift
  shift
  goto parse
)
if /I "%~1"=="--cable" (
  set "CABLE=%~2"
  shift
  shift
  goto parse
)
if /I "%~1"=="--bitstream" (
  set "BITSTREAM=%~2"
  shift
  shift
  goto parse
)
if /I "%~1"=="--spi" (
  set "TARGET=spi"
  shift
  goto parse
)
if /I "%~1"=="--sram" (
  set "TARGET=sram"
  shift
  goto parse
)
if /I "%~1"=="spi" (
  set "TARGET=spi"
  shift
  goto parse
)
if /I "%~1"=="sram" (
  set "TARGET=sram"
  shift
  goto parse
)
if /I "%~1"=="--help" goto usage
if /I "%~1"=="-h" goto usage
echo unknown argument: %~1
goto usage_fail

:parsed
if not exist "%BITSTREAM%" (
  echo bitstream not found: %BITSTREAM%
  exit /b 1
)

set "ACTUAL_SHA256="
for /f "skip=1 tokens=1" %%H in ('certutil -hashfile "%BITSTREAM%" SHA256') do (
  if not defined ACTUAL_SHA256 set "ACTUAL_SHA256=%%H"
)
set "ACTUAL_SHA256=%ACTUAL_SHA256: =%"
if /I not "%ACTUAL_SHA256%"=="%EXPECTED_SHA256%" (
  echo bitstream SHA-256 mismatch
  echo expected %EXPECTED_SHA256%
  echo actual   %ACTUAL_SHA256%
  exit /b 1
)

where "%LOADER%" >nul 2>&1
if errorlevel 1 (
  where openFPGALoader >nul 2>&1
  if errorlevel 1 (
    if "%DRY_RUN%"=="0" (
      echo openFPGALoader.exe is required
      exit /b 1
    )
  ) else (
    set "LOADER=openFPGALoader"
  )
)

set "CABLE_ARGS="
if not "%CABLE%"=="" set "CABLE_ARGS=-c %CABLE%"

echo bitstream %BITSTREAM%
echo sha256 %ACTUAL_SHA256%
if /I "%TARGET%"=="spi" (
  echo target SPI flash board=%BOARD% cable=%CABLE%
  echo command %LOADER% -b %BOARD% %CABLE_ARGS% -f "%BITSTREAM%"
) else (
  echo target SRAM board=%BOARD% cable=%CABLE%
  echo command %LOADER% -b %BOARD% %CABLE_ARGS% "%BITSTREAM%"
)

if "%DRY_RUN%"=="1" (
  echo dry-run: flash not executed
  exit /b 0
)

if /I "%TARGET%"=="spi" (
  "%LOADER%" -b %BOARD% %CABLE_ARGS% -f "%BITSTREAM%"
) else (
  "%LOADER%" -b %BOARD% %CABLE_ARGS% "%BITSTREAM%"
)
if errorlevel 1 exit /b 1
echo flash complete
exit /b 0

:usage
echo Usage: flash_ecp5_windows.cmd [sram^|spi] [--sram^|--spi] [--dry-run] [--board NAME] [--cable NAME] [--bitstream PATH]
echo Default target is volatile SRAM. Use spi or --spi for persistent SPI flash.
exit /b 0

:usage_fail
echo Usage: flash_ecp5_windows.cmd [sram^|spi] [--sram^|--spi] [--dry-run] [--board NAME] [--cable NAME] [--bitstream PATH]
exit /b 2
