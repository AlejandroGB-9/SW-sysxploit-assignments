@echo off

:: Function to delete a file if it exists
if exist "app.db" (
    echo Deleting file: app.db
    del "app.db"
) else (
    echo File not found: app.db
)

if exist "vulnApp.py" (
    echo Deleting file: vulnApp.py
    del "vulnApp.py"
) else (
    echo File not found: vulnApp.py
)

if exist "windows_setup.bat" (
    echo Deleting file: windows_setup.bat
    del "windows_setup.bat"
) else (
    echo File not found: windows_setup.bat
)

if exist "partial_cleanup_windows.bat" (
    echo Deleting file: partial_cleanup_windows.bat
    del "partial_cleanup_windows.bat"
) else (
    echo File not found: partial_cleanup_windows.bat
)

if exist "linux_macOS_setup.sh" (
    echo Deleting file: linux_macOS_setup.sh
    del "linux_macOS_setup.sh"
) else (
    echo File not found: linux_macOS_setup.sh
)

if exist "partial_cleanup_linux_macos.sh" (
    echo Deleting file: partial_cleanup_linux_macos.sh
    del "partial_cleanup_linux_macos.sh"
) else (
    echo File not found: partial_cleanup_linux_macos.sh
)

if exist "complete_cleanup_linux_macos.sh" (
    echo Deleting file: complete_cleanup_linux_macos.sh
    del "complete_cleanup_linux_macos.sh"
) else (
    echo File not found: complete_cleanup_linux_macos.sh
)

if exist "100451059_100542779.zip" (
    echo Deleting file: 100451059_100542779.zip
    del "100451059_100542779.zip"
) else (
    echo File not found: 100451059_100542779.zip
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

if exist "static" (
    echo Deleting directory: static
    rmdir /s /q "static"
) else (
    echo Directory not found: static
)

:: Schedule the batch file for deletion
echo Scheduling batch file deletion...
del /f /q "%~f0"

echo Cleanup completed. The batch file will now delete itself.
