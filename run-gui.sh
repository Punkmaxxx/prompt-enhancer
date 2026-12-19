#!/usr/bin/env bash
# 🤠 Prompt Enhancer — Launch the desktop GUI
set -euo pipefail

cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d .venv ]; then
    source .venv/bin/activate
fi

# Verify flet is available
if ! python -c "import flet" 2>/dev/null; then
    echo "❌ Flet is not installed. Install it with:"
    echo "   pip install 'prompt-enhancer[gui]'"
    echo "   # or: pip install flet"
    exit 1
fi

exec python -m prompt_enhancer.gui "$@"