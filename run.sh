#!/usr/bin/env sh
# Запуск ассемблера и интерпретатора УВМ.
# Флаг --clean переключает на версию исходников без комментариев.
set -e
cd "$(dirname "$0")"
PY=python3
if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
fi
if [ "$1" = "--clean" ]; then
    shift
    export UVM_SRC=src_clean
fi
exec "$PY" main.py "$@"
