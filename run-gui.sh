#!/usr/bin/env bash
# 🤠 Prompt Enhancer — Launch the desktop GUI
set -euo pipefail

cd "$(dirname "$0")"

# ── Locate venv Python ──────────────────────────────────────────────
if [ -f .venv/bin/python ]; then
    PYTHON=".venv/bin/python"
elif [ -f .venv/Scripts/python.exe ]; then
    PYTHON=".venv/Scripts/python.exe"          # Windows fallback
else
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
    if [ -f .venv/bin/python ]; then
        PYTHON=".venv/bin/python"
    else
        echo "❌ Failed to create venv. Do it manually:"
        echo "   python3 -m venv .venv"
        exit 1
    fi
fi

# ── Auto-install missing deps ───────────────────────────────────────
if ! "$PYTHON" -c "import flet, requests" 2>/dev/null; then
    echo "📦 Installing dependencies (flet, requests, typer, rich...)..."
    "$PYTHON" -m pip install -e ".[gui]" -q 2>&1 | tail -3
    echo "✅ Dependencies installed"
fi

exec "$PYTHON" -m prompt_enhancer.gui "$@"