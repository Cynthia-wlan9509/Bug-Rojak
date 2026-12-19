@echo off
setlocal
cd /d "%~dp0"
rem Mock mode never talks to the real Discord channel, even if this PC has a bot token.
if /i "%~1"=="mock" (set "BR_MOCK=1" & set "DISCORD_BOT_TOKEN=" & set "DISCORD_CHANNELS=") else (set "BR_MOCK=")
if not defined CODEX_BIN (
    for /f "delims=" %%I in ('where codex 2^>nul') do if not defined CODEX_BIN set "CODEX_BIN=%%I"
)
if not defined CODEX_BIN (
    for /f "delims=" %%I in ('powershell -NoProfile -Command "(Get-AppxPackage OpenAI.Codex).InstallLocation"') do set "CODEX_BIN=%%I\app\resources\codex.exe"
)
set "PORT=8000"
netstat -ano | findstr LISTENING | findstr :8000 >nul && set "PORT=8010"
echo Codex: %CODEX_BIN%
echo Port: %PORT%
start "" /min cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:%PORT%"
.venv\Scripts\python -m uvicorn app.server:app --host 127.0.0.1 --port %PORT%
