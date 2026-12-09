@echo off
rem Builds the engine the Tauri app runs as a sidecar: src-tauri\engine-res\savegarage-engine.exe
rem Needs: pip install -r requirements.txt pyinstaller. Then:
rem   cargo install tauri-cli --version "^2"
rem   cd src-tauri && cargo tauri build
cd /d "%~dp0.."
set ROOT=%CD%

python -m PyInstaller "%ROOT%\engine\main.py" --name savegarage-engine --onefile --noconsole --noconfirm --clean ^
  --distpath "%ROOT%\build_out\engine" --workpath "%ROOT%\build_out\engine-work" --specpath "%ROOT%\build_out\engine-build" ^
  --paths "%ROOT%\engine" ^
  --add-data "%ROOT%\vendor;vendor" --add-data "%ROOT%\ui;ui" --add-data "%ROOT%\docs\GUIDE.md;docs" ^
  --add-data "%ROOT%\NOTICE;." --add-data "%ROOT%\LICENSE;." --add-data "%ROOT%\LICENSES;LICENSES" --add-data "%ROOT%\THIRD-PARTY-NOTICES.md;." --add-data "%ROOT%\TERMS.md;." --add-data "%ROOT%\CREDITS.md;." --add-data "%ROOT%\README.md;." ^
  --hidden-import app --hidden-import money --hidden-import garlicmgr --hidden-import savedit --hidden-import statnames ^
  --hidden-import sqlite3 --hidden-import ipaddress --hidden-import select --hidden-import uuid --hidden-import hashlib ^
  --hidden-import tempfile --hidden-import argparse --hidden-import contextlib --hidden-import stat --hidden-import zipfile ^
  --hidden-import runpy --hidden-import urllib.parse ^
  --collect-all cryptography --collect-all psutil
if errorlevel 1 exit /b 1

if not exist "%ROOT%\src-tauri\engine-res" mkdir "%ROOT%\src-tauri\engine-res"
copy /y "%ROOT%\build_out\engine\savegarage-engine.exe" "%ROOT%\src-tauri\engine-res\savegarage-engine.exe" >nul
echo Built src-tauri\engine-res\savegarage-engine.exe
