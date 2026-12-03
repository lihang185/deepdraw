@echo off
setlocal
cd /d "%~dp0.."
if not defined DEEPDRAW_BASE_PYTHON set "DEEPDRAW_BASE_PYTHON=C:\python\Python312\python.exe"
"%DEEPDRAW_BASE_PYTHON%" data\convert_data_skp.py %*
set "conversion_result=%errorlevel%"
echo.
pause
exit /b %conversion_result%
