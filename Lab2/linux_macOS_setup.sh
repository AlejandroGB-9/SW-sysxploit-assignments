#!/bin/bash

# Check Python version
REQUIRED_PYTHON_VERSION="3.8"
if command -v python &>/dev/null; then
    COMMAND='python'
elif command -v python3 &>/dev/null; then
    COMMAND='python3'
else
    echo "Python is not installed"
    exit 1
fi

echo "Using `$COMMAND -V`"

PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
if [[ "$(echo -e "$PYTHON_VERSION\n$REQUIRED_PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_PYTHON_VERSION" ]]; then
    echo "Error: Python 3.8 or higher is required. Your version is $PYTHON_VERSION"
    exit 1
fi

# Create a virtual environment
if [ ! -d "venv" ]; then
    eval $COMMAND -m venv venv
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi

# Activate the virtual environment
echo ""
echo "Activating your virtual environment, running the following command:"
echo "source venv/bin/activate"
echo ""

# Install Flask
source venv/bin/activate
echo "Installing Flask."
pip install flask
echo ""
echo "Flask has been installed."
echo""

echo "Setup and activation complete. You can now run the app."
echo ""
echo "Run the following command to run the app:"
echo "source venv/bin/activate"
echo ""
echo "Open the your browser on 'http://127.0.0.1:5000' to access the app."
echo""
echo "To exit the virtual environment type 'deactivate' on your terminal."
echo ""

echo "python vulnApp.py"
eval $COMMAND vulnApp.py