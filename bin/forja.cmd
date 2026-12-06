@echo off
rem FORJA launcher for cmd.exe and PowerShell.
setlocal
if defined FORJA_PYTHON (set "PY=%FORJA_PYTHON%") else (set "PY=python")
"%PY%" -X utf8 "%~dp0forja.py" %*
exit /b %ERRORLEVEL%
