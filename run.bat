@echo off
set "PYQT6_QT6=%~dp0.venv\Lib\site-packages\PyQt6\Qt6\bin"
set "PATH=%PYQT6_QT6%;C:\Windows\System32;C:\Windows;C:\Windows\System32\Wbem;C:\Windows\System32\WindowsPowerShell\v1.0;%~dp0.venv\Scripts"
"%~dp0.venv\Scripts\python.exe" "%~dp0main.py"
pause
