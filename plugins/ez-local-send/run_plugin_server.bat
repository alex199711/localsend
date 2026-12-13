@echo off
setlocal
if not defined EZLB_ROOT set "EZLB_ROOT=C:\Tools\EZ_Local_Bridge_V1.0"
set "PYTHON=%EZLB_ROOT%\.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  >&2 echo EZ Local Bridge Python environment not found: "%PYTHON%"
  exit /b 2
)
if not exist "%EZLB_ROOT%\ez_local_bridge\localsend.py" (
  >&2 echo EZ Local Bridge package not found under: "%EZLB_ROOT%"
  exit /b 3
)
"%PYTHON%" "%~dp0plugin_server.py"
exit /b %ERRORLEVEL%
