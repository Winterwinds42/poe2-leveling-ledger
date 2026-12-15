@echo off
rem Copies the latest built leveling guide to the website and uploads it if it changed.
cd /d "%~dp0"
python -I publish.py
echo.
echo The site shows a new copy within a minute or two: https://winterwinds42.github.io/poe2-leveling-ledger/
pause
