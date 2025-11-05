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

if exist "vuln_app_all.py" (
    echo Deleting file: vuln_app_all.py
    del "vuln_app_all.py"
) else (
    echo File not found: vuln_app_all.py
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

:: Schedule the batch file for deletion
echo Scheduling batch file deletion...
del /f /q "%~f0"

echo Cleanup completed. The batch file will now delete itself.
