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
delete_file "counter.txt"
delete_file "app.db"
delete_directory "uploads"
delete_directory "venv"

echo "Cleanup completed."
