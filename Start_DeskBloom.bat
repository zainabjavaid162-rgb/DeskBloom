@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto setup
py -3.12 -m venv .venv || py -3.11 -m venv .venv || goto missing
:setup
if exist .venv\ready goto launch
echo Setting up DeskBloom. First launch requires internet and may take several minutes.
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto failed
echo ready>.venv\ready
:launch
.venv\Scripts\python.exe app.py || goto failed
exit /b 0
:missing
echo Install 64-bit Python 3.12 with Tcl/Tk and the Python launcher from python.org.
:failed
pause
exit /b 1
