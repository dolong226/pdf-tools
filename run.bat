@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Lan dau chay: dang cai dat, vui long doi vai phut...
    py -3.12 -m venv .venv 2>nul || python -m venv .venv
    if errorlevel 1 (
        echo Khong tim thay Python. Hay cai Python 3.10-3.13 tu https://www.python.org
        pause
        exit /b 1
    )
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 (
        echo Cai dat that bai.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" app.py %*
if errorlevel 1 pause
