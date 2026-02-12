@echo off
REM ========================================
REM Git Setup Script - Books Database
REM ========================================

echo.
echo ======================================
echo  GIT SETUP - Books Database v1.0.0
echo ======================================
echo.

REM Check if git is installed
where git >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Git not installed!
    echo Please download from: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo [OK] Git is installed
echo.

REM Initialize repository
echo [1/6] Initializing Git repository...
if not exist .git (
    git init
    echo [OK] Repository initialized
) else (
    echo [INFO] Repository already initialized
)
echo.

REM Add all files
echo [2/6] Adding files to staging...
git add .
echo [OK] Files added
echo.

REM Show status
echo [3/6] Repository status:
git status --short
echo.

REM Create initial commit
echo [4/6] Creating initial commit...
git commit -m "Initial commit: Books Database v1.0.0 - Complete project with dashboard, CLI, tests and docs"
if %ERRORLEVEL% EQU 0 (
    echo [OK] Initial commit created
) else (
    echo [INFO] No changes to commit or already committed
)
echo.

REM Configure default branch
echo [5/6] Setting default branch to 'main'...
git branch -M main
echo [OK] Branch configured
echo.

REM Instructions for GitHub
echo [6/6] Next steps:
echo.
echo ==========================================
echo  CREATE GITHUB REPOSITORY
echo ==========================================
echo.
echo 1. Go to: https://github.com/new
echo 2. Repository name: books-database
echo 3. Description: Complete Books Database Management System with Dashboard and CLI
echo 4. Choose: Public (recommended for portfolio)
echo 5. DO NOT initialize with README, .gitignore or license
echo 6. Click "Create repository"
echo.
echo After creating the repository, run:
echo.
echo   git remote add origin https://github.com/YOUR-USERNAME/books-database.git
echo   git push -u origin main
echo.
echo ==========================================

pause
