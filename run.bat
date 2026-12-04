@echo off
rem Запуск ассемблера и интерпретатора УВМ.
rem Аргумент --clean переключает на версию исходников без комментариев.
setlocal
cd /d "%~dp0"
set PY=python
if exist ".venv\Scripts\python.exe" set PY=.venv\Scripts\python.exe
if "%~1"=="--clean" (
    shift
    set UVM_SRC=src_clean
)
"%PY%" main.py %*
