@echo off
echo ========================================
echo  RAG Documentation Q&A System
echo ========================================
echo.

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo.
    echo Please run SETUP.bat first to set up the project.
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Starting application...
call venv\Scripts\activate.bat

REM Check for .env file
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo.
    echo Please create .env file with your OpenAI API key:
    echo   OPENAI_API_KEY=sk-proj-your-api-key-here
    echo.
    echo Press Ctrl+C to exit and create .env file
    echo Or press any key to continue anyway...
    pause
)

REM Run the application
echo.
echo Starting Streamlit...
echo The app will open in your browser at http://localhost:8501
echo.
echo Press Ctrl+C to stop the application
echo.
streamlit run app.py

REM Deactivate when done
deactivate
