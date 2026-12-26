@echo off
setlocal
cd /d "%~dp0"
rem Keep this separate from the environment created by the old launcher.
set "VENV=.venv313"
if exist "%VENV%\Scripts\python.exe" goto setup
py -3.13 -m venv "%VENV%" || goto missing
:setup
rem The copied requirements record is invalidated if dependencies change.
if not exist "%VENV%\requirements.installed.txt" goto install
fc /b requirements.txt "%VENV%\requirements.installed.txt" >nul 2>&1
if not errorlevel 1 goto launch
:install
echo Setting up DeskBloom. First launch requires internet.
"%VENV%\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
copy /y requirements.txt "%VENV%\requirements.installed.txt" >nul || goto failed
:launch
"%VENV%\Scripts\python.exe" app.py || goto failed
exit /b 0
:missing
echo Install 64-bit Python 3.13 with Tcl/Tk and the Python launcher from python.org.
:failed
pause
exit /b 1
