#!/usr/bin/env bash
# 🤠 Prompt Enhancer — Launch the DearPyGui desktop app
set -euo pipefail

cd "$(dirname "$0")"

if [ -f .venv/bin/python ]; then
    PYTHON=".venv/bin/python"
elif [ -f .venv/Scripts/python.exe ]; then
    PYTHON=".venv/Scripts/python.exe"
else
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
    PYTHON=".venv/bin/python"
fi

# Auto-install missing deps
if ! "$PYTHON" -c "import dearpygui, requests" 2>/dev/null; then
    echo "📦 Installing dependencies (dearpygui, requests, typer, rich...)..."
    "$PYTHON" -m pip install -e . dearpygui -q
    echo "✅ Dependencies installed"
fi

exec "$PYTHON" -m prompt_enhancer.dpg_gui "$@"