@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -m agent.server
) else (
  python -m agent.server
)
pause
