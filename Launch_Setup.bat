@echo off
setlocal
cd /d "%~dp0"
set "MANIFEST=%~1"
if "%MANIFEST%"=="" set "MANIFEST=examples\project_manifest.example.json"
py -3.11 -m setup_manager.gui --manifest "%MANIFEST%"
if errorlevel 1 (
  echo.
  echo Setup Manager could not start. Check that Python 3.11 and Tkinter are installed.
  pause
)
endlocal
