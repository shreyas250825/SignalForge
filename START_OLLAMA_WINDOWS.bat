@echo off
cd /d "%~dp0"
where ollama >nul 2>&1
if errorlevel 1 (
  echo Ollama is not installed; its AI copilot is optional.
  echo Install Ollama at https://ollama.com/download and run ollama pull qwen3:4b
) else (
  echo Checking locally installed Ollama models...
  ollama list
)
call START_WINDOWS.bat
