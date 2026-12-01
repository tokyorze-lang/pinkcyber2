@echo off
setlocal
cd /d "%~dp0"
echo ================================================
echo       PINK CYBER - WINDOWS EXE BUILDER
echo ================================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3.11 x64 nao encontrado neste computador de COMPILACAO.
  echo O computador que receber o EXE nao precisara do Python.
  pause
  exit /b 1
)
py -3.11 -m venv .venv
if errorlevel 1 goto error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto error
pip install -r requirements.txt
if errorlevel 1 goto error
pyinstaller --noconfirm --clean --onefile --windowed --name PinkCyber --add-data "pink_cyber\rules;pink_cyber\rules" --collect-all yara run_gui.py
if errorlevel 1 goto error
echo.
echo BUILD CONCLUIDO!
echo Executavel independente: dist\PinkCyber.exe
echo Copie somente PinkCyber.exe para outro Windows 10/11 x64.
pause
exit /b 0
:error
echo.
echo O build falhou. Leia as mensagens acima.
pause
exit /b 1
