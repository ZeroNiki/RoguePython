#!/usr/bin/env bash

set -e

if ! command -v python3 &> /dev/null; then
    echo "Python3 не найден. Установите Python 3.x"
    exit 1
fi

if ! command -v pip &> /dev/null; then
    echo "pip не найден. Установите pip"
    exit 1
fi

if [ -f "requirements.txt" ]; then
    echo "Устанавливаем зависимости из requirements.txt..."
    pip3 install -r requirements.txt --break-system-packages
else
    echo "requirements.txt не найден, пропускаем установку зависимостей."
fi

if [[ "$OS" == *"Windows"* ]] || [[ "$OSTYPE" == "msys"* ]]; then
    if ! python3 -c "import curses" &> /dev/null; then
        echo "Устанавливаем windows-curses для Windows..."
        pip install windows-curses
    fi
fi

echo "Запуск main.py..."
python3 main.py
