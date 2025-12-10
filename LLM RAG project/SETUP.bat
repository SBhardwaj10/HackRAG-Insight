@echo off
echo ========================================
echo  RAG Documentation Q&A System
echo  Windows Setup Script
echo ========================================
echo.

REM Check if Python is installed
echo [Step 1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERROR: Python is not installed!
    echo.
    echo Please install Python first:
    echo 1. Go to: https://www.python.org/downloads/
    echo 2. Download Python 3.8 or higher
    echo 3. Install and CHECK "Add Python to PATH"
    echo 4. Run this script again
    echo.
    pause
    exit /b 1
)

python --version
echo Python found!
echo.

REM Create virtual environment
echo [Step 2/4] Creating virtual environment...
if exist "venv" (
    echo Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created!
)
echo.

REM Activate virtual environment
echo [Step 3/4] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo.
    echo ERROR: Cannot activate virtual environment
    echo.
    echo Try this fix:
    echo 1. Open PowerShell as Administrator
    echo 2. Run: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
    echo 3. Type Y and press Enter
    echo 4. Run this script again
    echo.
    pause
    exit /b 1
)
echo Virtual environment activated!
echo.

REM Install dependencies
echo [Step 4/4] Installing dependencies...
echo This may take 2-5 minutes. Please wait...
echo.
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

REM Check for .env file
echo ========================================
echo Checking configuration...
echo ========================================
echo.

if exist ".env" (
    echo [OK] .env file found!
) else (
    echo [WARNING] .env file not found!
    echo.
    echo Creating .env template...
    echo OPENAI_API_KEY=your-api-key-here > .env
    echo.
    echo NEXT STEP: Edit .env file and add your OpenAI API key
    echo.
)

echo.
echo ========================================
echo  Setup Complete!
echo ========================================
echo.

if not exist ".env" (
    echo IMPORTANT: Before running the app:
    echo 1. Open .env file in Notepad
    echo 2. Replace "your-api-key-here" with your actual API key
    echo 3. Save the file
    echo.
) else (
    findstr /C:"your-api-key-here" .env >nul
    if not errorlevel 1 (
        echo IMPORTANT: Update your API key in .env file!
        echo.
    ) else (
        echo Ready to run! Use RUN.bat to start the application
        echo.
    )
)

echo For detailed instructions, see WINDOWS_SETUP.md
echo.
pause
