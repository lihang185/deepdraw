@echo off
setlocal
cd /d "%~dp0"
if not defined DEEPDRAW_BASE_PYTHON set "DEEPDRAW_BASE_PYTHON=C:\python\Python312\python.exe"
if not exist "importers\openskp\_openskp.cp312-win_amd64.pyd" (
  echo Build OpenSKP first: powershell -File scripts/build_openskp.ps1 -Install
  exit /b 1
)
"%DEEPDRAW_BASE_PYTHON%" -m PyInstaller --noconfirm packaging/base.spec
exit /b %errorlevel%
