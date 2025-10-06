@echo off
REM Test runner script for Collaborative Drawing App (Windows)

echo Running Collaborative Drawing App Tests
echo ==========================================
echo.

REM Check if virtual environment is activated
if not defined VIRTUAL_ENV (
    echo Warning: Virtual environment not detected
    echo Please activate your virtual environment first:
    echo   .\venv\Scripts\activate
    echo.
    set /p continue="Continue anyway? (y/n): "
    if /i not "%continue%"=="y" exit /b 1
)

REM Check if pytest is installed
where pytest >nul 2>nul
if %errorlevel% neq 0 (
    echo pytest not found. Installing test dependencies...
    pip install -r backend\requirements.txt
)

echo Test dependencies OK
echo.

REM Run backend tests
echo Running Backend Tests...
echo ----------------------------
pytest backend\tests\ -v --tb=short

if %errorlevel% equ 0 (
    echo.
    echo Backend tests passed!
) else (
    echo.
    echo Backend tests failed!
    exit /b 1
)

echo.
echo ==========================================
echo All backend tests completed successfully!
echo.
echo Frontend tests:
echo    Open frontend\tests\test_runner.html in your browser
echo    or visit: http://localhost:8000/static/../tests/test_runner.html
echo.
echo For coverage report, run:
echo    pytest backend\tests\ --cov=backend --cov-report=html
echo    Then open htmlcov\index.html
