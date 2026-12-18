@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
where py >nul 2>&1 && set "PY=py -3"
%PY% -m pip install -r backend\requirements.txt
if errorlevel 1 (
 echo.
 echo Could not install the required Python packages. Check Python and internet.
 pause
 exit /b 1
)
echo Installed! You can now demonstrate the app without internet.
echo Double-click START_WINDOWS.bat.
pause
