@echo off

:: Check if Python 3.8 or higher is installed
python --version 2>nul | findstr /r "Python 3\.[8-9][0-9]*" >nul
if errorlevel 1 (
    echo Error: Python 3.8 or higher is required.
    exit /b 1
)

:: Create a virtual environment
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

:: Activate virtual environment
echo Activating your virtual environment, running the following command:
echo venv\Scripts\activate.bat

:: Install Flask
call venv\Scripts\activate.bat
echo Installing Flask.
pip install flask
echo Flask has been installed.

echo Setup and activation complete. You can now run the app.
echo
echo Run the following command to run the app:
echo python vulnApp.py
echo
echo Open your browser on 'http://127.0.0.1:5000' to access the app.
echo
echo To exit the virtual environment type the following command on your terminal:
echo call venv\Scripts\deactivate.bat

python vulnApp.py