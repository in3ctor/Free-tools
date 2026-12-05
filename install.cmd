@echo off
rem in3ctor installer for Windows (double-click or run in cmd)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %*
