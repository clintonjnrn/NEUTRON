# NEUTRON AI - Production Build Script

# 1. Pre-build Maintenance
if (-not (Test-Path "database")) { New-Item -ItemType Directory "database" }
python train.py
python skills/app_scanner.py

# 2. Run PyInstaller with explicit spaCy model and DLL inclusion
python -m PyInstaller --noconfirm --onedir --windowed --name "NEUTRON AI" --icon "assets/icons/plus.png" `
--add-data "config.json;." `
--add-data "assets;assets" `
--add-data "database;database" `
--add-data "data;data" `
--add-data "skills;skills" `
--add-data "core;core" `
--add-data "ABOUT_NEUTRON.md;." `
--collect-all customtkinter `
--collect-all chatterbot `
--collect-all chatterbot_corpus `
--collect-all spacy `
--collect-all en_core_web_sm `
--add-binary "$((Get-Command python).Source.Replace('python.exe', 'python312.dll'));." `
--hidden-import pywhatkit `
--hidden-import wikipedia `
--hidden-import pyautogui `
--hidden-import yaml `
app.py