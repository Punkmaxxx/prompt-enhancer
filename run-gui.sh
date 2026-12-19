#!/usr/bin/env bash
# 🤠 Prompt Enhancer — Launch the desktop GUI
set -euo pipefail

cd "$(dirname "$0")"

# Locate the venv Python
if [ -f .venv/bin/python ]; then
    PYTHON=".venv/bin/python"
elif [ -f .venv/Scripts/python.exe ]; then
    PYTHON=".venv/Scripts/python.exe"        # Windows fallback
else
    echo "❌ Virtual environment not found. Create one first:"
    echo "   python3 -m venv .venv"
    echo "   source .venv/bin/activate"
    echo "   pip install -e '.[gui]'"
    exit 1
fi

# Verify dependencies
if ! "$PYTHON" -c "import flet, requests" 2>/dev/null; then
    echo "❌ Missing dependencies. Install them with:"
    echo "   source .venv/bin/activate"
    echo "   pip install -e '.[gui]'"
    exit 1
fi

exec "$PYTHON" -m prompt_enhancer.gui "$@"