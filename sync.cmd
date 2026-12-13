@echo off
setlocal
python "%~dp0scripts\sync.py" %*
set EXITCODE=%ERRORLEVEL%
echo %CMDCMDLINE% | find /i "/c" >nul
if not errorlevel 1 pause
exit /b %EXITCODE%
