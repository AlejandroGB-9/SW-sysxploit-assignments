#!/bin/bash

# Function to delete a file if it exists
delete_file() {
    if [ -f "$1" ]; then
        echo "Deleting file: $1"
        rm "$1"
    else
        echo "File not found: $1"
    fi
}

# Function to delete a directory if it exists
delete_directory() {
    if [ -d "$1" ]; then
        echo "Deleting directory: $1"
        rm -rf "$1"
    else
        echo "Directory not found: $1"
    fi
}

# Cleanup files and directories
delete_file "app.db"
delete_file "vulnApp.py"
delete_file "linux_macOS_setup.sh"
delete_file "windows_setup.bat"
delete_file "partial_cleanup_windows.bat"
delete_file "partial_cleanup_linux_macos.sh"
delete_file "complete_cleanup_windows.bat"
delete_file "100451059_100542779.zip"
delete_directory "uploads"
delete_directory "venv"
delete_directory "static"

# Schedule the script to delete itself
echo "Scheduling script deletion..."
rm -- "$0" &

echo "Cleanup completed. The script will now delete itself."

# Exit
exit 0

