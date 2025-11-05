#!/bin/bash

# Check Python version
REQUIRED_PYTHON_VERSION="3.8"
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
if [[ ! "$PYTHON_VERSION" > "$REQUIRED_PYTHON_VERSION" ]]; then
    echo "Error: Python 3.8 or higher is required. Your version is $PYTHON_VERSION"
    exit 1
fi

# Create a virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi

# Activate the virtual environment
echo "Activating your virtual environment, running the following command:"
echo "source venv/bin/activate"

# Install Flask
source venv/bin/activate
echo "Installing Flask."
pip install flask
echo "Flask has been installed."

echo "Setup and activation complete. You can now run the app.\n"
echo "Run the following command to run the app:"
echo "python vuln_app_all.py"
echo "\nOpen the your browser on 'http//127.0.0.1:5000' to access the app.\n"
echo "To exit the virtual environment type 'deactivate' on your terminal."


