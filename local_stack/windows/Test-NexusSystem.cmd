@echo off
REM NEXUS Systemcheck (nur lesend). Doppelklick oder: Test-NexusSystem.cmd DEV-LEGION-LT
set DEV=%1
if "%DEV%"=="" (powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Test-NexusSystem.ps1") else (powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Test-NexusSystem.ps1" -Device %DEV%)
pause
