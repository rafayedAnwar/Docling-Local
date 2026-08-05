@echo off
cd /d "%~dp0"

set "VENV_DIR=%~dp0venv"
set "VENV_PYTHON=%VENV_DIR%\Scripts\python.exe"
set "INSTALL_MARKER=%VENV_DIR%\.deps_installed"

if not exist "%VENV_PYTHON%" (
    echo Creating virtual environment...
    python -m venv venv
)

if not exist "%VENV_PYTHON%" (
    echo Failed to create virtual environment.
    pause
    exit /b 1
)

if not exist "%INSTALL_MARKER%" (
    echo Installing dependencies for the first time...
    "%VENV_PYTHON%" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 (
        echo Dependency installation failed.
        pause
        exit /b 1
    )
    type nul > "%INSTALL_MARKER%"
)

echo Starting Docling Converter...
echo Open the URL shown in the terminal when the server is ready.
"%VENV_PYTHON%" main.py

exit /b 0
