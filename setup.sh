#!/bin/bash
set -e

echo "Setting up wid..."

# Check Python 3
if ! command -v python3 &>/dev/null; then
    echo "ERROR: Python 3 is required. Install from https://python.org"
    exit 1
fi

# Create venv and install deps
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet

echo ""
echo "Done. Two manual steps required in System Settings:"
echo ""
echo "  1. Privacy & Security → Microphone       → allow Terminal"
echo "  2. Privacy & Security → Accessibility     → allow Terminal"
echo ""
echo "Then run:"
echo "  source venv/bin/activate && python whisperer.py"
echo ""

# Optional: install launchd agent to run on login
read -p "Run wid automatically on login? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    PLIST_SRC="$(pwd)/com.wid.plist"
    PLIST_DST="$HOME/Library/LaunchAgents/com.wid.plist"
    PYTHON_PATH="$(pwd)/venv/bin/python"

    sed "s|{{PYTHON_PATH}}|$PYTHON_PATH|g; s|{{SCRIPT_PATH}}|$(pwd)/whisperer.py|g" \
        "$PLIST_SRC" > "$PLIST_DST"

    launchctl load "$PLIST_DST"
    echo "Installed. wid will start on next login."
fi