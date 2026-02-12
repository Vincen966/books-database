@echo off
REM ========================================
REM Git Push Script - Books Database
REM ========================================

echo.
echo ======================================
echo  GIT PUSH - Books Database
echo ======================================
echo.

set /p username="Enter your GitHub username: "

if "%username%"=="" (
    echo [ERROR] Username required!
    pause
    exit /b 1
)

echo.
echo Repository URL: https://github.com/%username%/books-database.git
echo.

set /p confirm="Is this correct? (y/n): "

if /i not "%confirm%"=="y" (
    echo Push cancelled
    pause
    exit /b 0
)

echo.
echo [1/2] Adding remote origin...
git remote add origin https://github.com/%username%/books-database.git 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [INFO] Remote already exists, updating...
    git remote set-url origin https://github.com/%username%/books-database.git
)
echo [OK] Remote configured
echo.

echo [2/2] Pushing to GitHub...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==========================================
    echo  SUCCESS! Repository published to GitHub
    echo ==========================================
    echo.
    echo View your repository at:
    echo https://github.com/%username%/books-database
    echo.
) else (
    echo.
    echo [ERROR] Push failed
    echo.
    echo Possible issues:
    echo 1. Repository not created on GitHub
    echo 2. Wrong username
    echo 3. Authentication required
    echo.
    echo For authentication, you may need to:
    echo - Use Personal Access Token instead of password
    echo - Configure SSH keys
    echo.
    echo See: https://docs.github.com/en/authentication
)

pause
