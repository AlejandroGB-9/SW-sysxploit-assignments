@echo off

:: Function to delete a file if it exists
if exist "counter.txt" (
    echo Deleting file: counter.txt
    del "counter.txt"
) else (
    echo File not found: counter.txt
)

if exist "app.db" (
    echo Deleting file: app.db
    del "app.db"
) else (
    echo File not found: app.db
)

:: Function to delete a directory if it exists
if exist "uploads" (
    echo Deleting directory: uploads
    rmdir /s /q "uploads"
) else (
    echo Directory not found: uploads
)

if exist "venv" (
    echo Deleting directory: venv
    rmdir /s /q "venv"
) else (
    echo Directory not found: venv
)

echo Cleanup completed.
