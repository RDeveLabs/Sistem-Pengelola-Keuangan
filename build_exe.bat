@echo off
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --onefile --windowed --name Keuangan --collect-all customtkinter --add-data "assets;assets" app.py
pause
