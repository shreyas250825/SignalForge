@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
where py >nul 2>&1 && set "PY=py -3"
%PY% -c "import fastapi,uvicorn,pydantic" >nul 2>&1
if errorlevel 1 (
 echo Required Python packages are not installed.
 echo Run INSTALL_WINDOWS.bat once with internet access.
 pause
 exit /b 1
)
echo.
echo ================================================================
echo          SIGNALFORGE PRO 6.0  /  TRADING TERMINAL
echo ================================================================
echo Running locally at  http://127.0.0.1:4280
echo Swagger docs        http://127.0.0.1:4280/docs
echo Historical snapshot, no internet needed for the core demo.
echo Close the old SignalForge terminal first if port 4280 is occupied.
echo CTRL+C here to stop the research server.
echo ================================================================
echo.
start "" "http://127.0.0.1:4280/"
%PY% -m uvicorn backend.app.main:app --host 127.0.0.1 --port 4280
if errorlevel 1 (
 echo Server could not start. Check whether an old app is using port 4280.
 pause
)
