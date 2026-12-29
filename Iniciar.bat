@echo off
setlocal
cd /d "%~dp0"
set "PY=%ProgramFiles%\LibreOffice\program\python.exe"
if not exist "%PY%" set "PY=python"
if exist ".qt\PySide6\QtWidgets.pyd" goto start
echo Preparando o Viva Saude. A primeira abertura precisa de internet.
"%PY%" -m pip install --disable-pip-version-check --target .qt --upgrade PySide6-Essentials==6.9.2
if errorlevel 1 goto erro
:start
"%PY%" app.py
if not errorlevel 1 exit /b
:erro
echo Nao foi possivel iniciar o Viva Saude. Confira a mensagem acima.
pause
