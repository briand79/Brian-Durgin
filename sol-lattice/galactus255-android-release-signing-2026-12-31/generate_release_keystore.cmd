@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "CREDIT=Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
set "DRY_RUN=0"
set "OUT_DIR=%USERPROFILE%\sol-lattice-omega-prime-release-signing"
set "ALIAS=sol-lattice-omega-prime"
set "VALIDITY_DAYS=10000"
set "KEYSTORE_NAME=sol-lattice-omega-prime-release.keystore"

:parse
if "%~1"=="" goto parsed
if /I "%~1"=="--dry-run" (
  set "DRY_RUN=1"
  shift
  goto parse
)
if /I "%~1"=="--out-dir" (
  if "%~2"=="" (
    echo Missing value for --out-dir
    exit /b 1
  )
  set "OUT_DIR=%~2"
  shift
  shift
  goto parse
)
if /I "%~1"=="--alias" (
  if "%~2"=="" (
    echo Missing value for --alias
    exit /b 1
  )
  set "ALIAS=%~2"
  shift
  shift
  goto parse
)
if /I "%~1"=="--help" goto help
if /I "%~1"=="-h" goto help
echo Unknown argument: %~1
goto help_error

:help
echo Usage: generate_release_keystore.cmd [--dry-run] [--out-dir DIR] [--alias NAME]
echo.
echo Creates a private Android release keystore on this machine and prints the four
echo GitHub Actions secret values to paste into briand79/Brian-Durgin.
echo.
echo Never commit the keystore, the base64 file, or the passwords.
echo.
echo Options:
echo   --dry-run       Show the planned commands and exit without writing files
echo   --out-dir DIR   Directory for the keystore and secret text files
echo   --alias NAME    Key alias (default: sol-lattice-omega-prime^)
echo   --help          Show this help
exit /b 0

:help_error
echo Usage: generate_release_keystore.cmd [--dry-run] [--out-dir DIR] [--alias NAME]
exit /b 1

:parsed
set "KEYSTORE_PATH=%OUT_DIR%\%KEYSTORE_NAME%"
set "BASE64_PATH=%OUT_DIR%\ANDROID_KEYSTORE_BASE64.txt"
set "SECRETS_PATH=%OUT_DIR%\github-actions-secrets.txt"

echo %CREDIT%
echo.
echo Sol Lattice AI Omega Prime local release keystore generator
echo Output directory: %OUT_DIR%
echo Keystore path:    %KEYSTORE_PATH%
echo Key alias:        %ALIAS%
echo.

if "%DRY_RUN%"=="1" (
  echo Dry run only. No files will be written.
  echo Would create directory: %OUT_DIR%
  echo Would run: keytool -genkeypair -noprompt -keystore "%KEYSTORE_PATH%" -alias %ALIAS% -keyalg RSA -keysize 2048 -validity %VALIDITY_DAYS% -storetype PKCS12
  echo Would write base64: %BASE64_PATH%
  echo Would write secret names and values: %SECRETS_PATH%
  echo Would print GitHub Secrets:
  echo   ANDROID_KEYSTORE_BASE64
  echo   ANDROID_KEYSTORE_PASSWORD
  echo   ANDROID_KEY_ALIAS
  echo   ANDROID_KEY_PASSWORD
  echo Keep the keystore and passwords off GitHub except as Actions Secrets.
  exit /b 0
)

where keytool >nul 2>&1
if errorlevel 1 (
  if defined JAVA_HOME if exist "%JAVA_HOME%\bin\keytool.exe" (
    set "PATH=%JAVA_HOME%\bin;%PATH%"
  )
)
where keytool >nul 2>&1
if errorlevel 1 (
  echo keytool was not found. Install a JDK 17 or newer and retry.
  exit /b 1
)

if exist "%KEYSTORE_PATH%" (
  echo Refusing to overwrite existing keystore: %KEYSTORE_PATH%
  echo Move or rename the existing file, or pass a different --out-dir.
  exit /b 1
)

if not exist "%OUT_DIR%" mkdir "%OUT_DIR%"

for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "$b = New-Object byte[] 24; [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); -join ($b | ForEach-Object { $_.ToString('x2') })"`) do set "STORE_PASS=%%P"
if "%STORE_PASS%"=="" (
  echo Failed to generate a random keystore password.
  exit /b 1
)
set "KEY_PASS=%STORE_PASS%"

keytool -genkeypair -noprompt -keystore "%KEYSTORE_PATH%" -alias "%ALIAS%" -keyalg RSA -keysize 2048 -validity %VALIDITY_DAYS% -storetype PKCS12 -storepass "%STORE_PASS%" -keypass "%KEY_PASS%" -dname "CN=Sol Lattice AI Omega Prime, OU=Release, O=Sol Lattice, L=Local, ST=Local, C=US"
if errorlevel 1 (
  echo keytool failed.
  exit /b 1
)

powershell -NoProfile -Command "[Convert]::ToBase64String([IO.File]::ReadAllBytes('%KEYSTORE_PATH%')) | Set-Content -NoNewline -Encoding ascii '%BASE64_PATH%'"
if errorlevel 1 (
  echo Failed to base64-encode the keystore.
  exit /b 1
)

> "%SECRETS_PATH%" (
  echo ANDROID_KEYSTORE_BASE64=
  type "%BASE64_PATH%"
  echo.
  echo ANDROID_KEYSTORE_PASSWORD=%STORE_PASS%
  echo ANDROID_KEY_ALIAS=%ALIAS%
  echo ANDROID_KEY_PASSWORD=%KEY_PASS%
)

echo.
echo Keystore created. Paste these four GitHub Actions Secrets:
echo.
echo ANDROID_KEYSTORE_BASE64
echo   file: %BASE64_PATH%
echo ANDROID_KEYSTORE_PASSWORD
echo   %STORE_PASS%
echo ANDROID_KEY_ALIAS
echo   %ALIAS%
echo ANDROID_KEY_PASSWORD
echo   %KEY_PASS%
echo.
echo All four values are also saved in: %SECRETS_PATH%
echo Keep that file, the keystore, and the passwords private.
echo Do not commit them to GitHub.
echo.
echo %CREDIT%
exit /b 0
