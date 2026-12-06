@echo off
rem Starts the live demo (Chapter 6). Task Scheduler runs this at logon, with "Start in" = the repo folder.
rem Waits 60 s so the network and the MT5 terminal are ready after Windows starts. If the program stops
rem with an error it is started again 5 minutes later (it takes over its MT5 orders after the warm-up);
rem a clean stop (Ctrl+C, exit code 0) ends this script.
cd /d "%~dp0.."
timeout /t 60 /nobreak > nul
:start
".venv\Scripts\python.exe" -m live_demo.main
if %errorlevel% equ 0 exit /b 0
echo %date% %time% live_demo.main stopped with exit code %errorlevel%; restarting in 5 minutes >> "live_demo\logs\run_live.log"
timeout /t 300 /nobreak > nul
goto start
