@echo off
setlocal
cd /d "%~dp0"

set "VENV_PYW=%~dp0.venv\Scripts\pythonw.exe"
set "VENV_PY=%~dp0.venv\Scripts\python.exe"
set "APP=%~dp0app.py"

if not exist "%VENV_PYW%" goto setup
if not exist "%~dp0runtime\ffmpeg.exe" goto models
if not exist "%~dp0runtime\base.bin" goto models
if not exist "%~dp0runtime\qwen.gguf" goto models
if not exist "%~dp0runtime\Release\whisper-cli.exe" goto models
if not exist "%~dp0runtime\llm\llama-completion.exe" goto models
goto run

:setup
echo [VideoLeaf] First run: creating the environment and downloading dependencies...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
if errorlevel 1 (
    echo [VideoLeaf] Setup failed. Read the messages above, then run start.bat again.
    pause
    exit /b 1
)
goto run

:models
echo [VideoLeaf] Local runtime or models are missing. Downloading them now...
"%VENV_PY%" "%~dp0download_models.py"
if errorlevel 1 (
    echo [VideoLeaf] Download failed. Check your network and run start.bat again.
    pause
    exit /b 1
)

:run
start "" "%VENV_PYW%" -X utf8 "%APP%" %*
if errorlevel 1 (
    echo [VideoLeaf] Failed to start app.py.
    pause
    exit /b 1
)
exit /b 0
