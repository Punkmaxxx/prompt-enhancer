#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [ -f .venv/bin/python ]; then
    PYTHON=".venv/bin/python"
elif [ -f .venv/Scripts/python.exe ]; then
    PYTHON=".venv/Scripts/python.exe"
else
    echo "Creating venv..."
    python3 -m venv .venv
    PYTHON=".venv/bin/python"
fi

if ! "$PYTHON" -c "import dearpygui" 2>/dev/null; then
    echo "Installing dearpygui..."
    "$PYTHON" -m pip install dearpygui -q
fi

exec "$PYTHON" -m prompt_enhancer.dpg_showcase "$@"