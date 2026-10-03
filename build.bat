@echo off
rem Dong goi app thanh mot file dist\PDFTools.exe, chay duoc tren may khong cai Python.
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Chua co moi truong .venv. Hay chay run.bat mot lan truoc.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --quiet pyinstaller
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --name PDFTools ^
    --add-data "static;static" ^
    --exclude-module tkinter ^
    app.py
if errorlevel 1 (
    echo Dong goi that bai.
    pause
    exit /b 1
)

echo.
echo Xong: dist\PDFTools.exe
