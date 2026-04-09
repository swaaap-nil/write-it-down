# wid

Hold a hotkey, say something, release. It transcribes and pastes wherever your cursor is. If no text field is focused, the text is copied to clipboard.

Runs fully local. No API key. No internet. No data leaves your machine.

## Requirements

- macOS
- Python 3.9+

## Setup

```bash
git clone https://github.com/swaaap-nil/write-it-down
cd wid
chmod +x setup.sh
./setup.sh
```

The script will:
1. Create a Python virtual environment
2. Install all dependencies
3. Ask if you want wid to run automatically on login

## Permissions (manual — macOS requirement)

After setup, grant two permissions in **System Settings → Privacy & Security**:

- **Microphone** → enable for Terminal
- **Accessibility** → enable for Terminal

These cannot be granted from a script. You only need to do this once per machine.

## Usage

```bash
source venv/bin/activate
python whisperer.py
```

- **Hold** right-Option → low beep → speak
- **Release** → high beep → text is pasted at your cursor
- If no text field is focused, text is in your clipboard

## Configuration

Open `whisperer.py` and change these two lines at the top:

```python
HOTKEY     = keyboard.Key.alt_r   # right-Option
MODEL_SIZE = "base"               # tiny | base | small | medium
```

**Hotkey options:**
- `keyboard.Key.alt_r` — right Option
- `keyboard.Key.alt` — left Option
- `keyboard.Key.f13` — F13 (no side effects, requires extended keyboard)
- `keyboard.Key.ctrl_r` — right Control

**Model sizes:**

| Model | Size | Speed | Accuracy |
|---|---|---|---|
| `tiny` | 75MB | instant | rough |
| `base` | 150MB | ~2s | good |
| `small` | 500MB | ~4s | better |
| `medium` | 1.5GB | ~8s | near-perfect |

Model is downloaded once on first run and cached forever.

## Run on login

`setup.sh` will ask if you want this. To do it manually:

```bash
sed "s|{{PYTHON_PATH}}|$(pwd)/venv/bin/python|g; s|{{SCRIPT_PATH}}|$(pwd)/whisperer.py|g" \
    com.wid.plist > ~/Library/LaunchAgents/com.wid.plist
launchctl load ~/Library/LaunchAgents/com.wid.plist
```

To uninstall from login:

```bash
launchctl unload ~/Library/LaunchAgents/com.wid.plist
rm ~/Library/LaunchAgents/com.wid.plist
```

## Logs

If running on login, output is written to:

```
/tmp/wid.log
/tmp/wid.error.log
```
