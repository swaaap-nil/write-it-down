#!/usr/bin/env python3
"""
Hold right-Option → speak → release → pastes transcribed text (or copies to clipboard)
Runs fully local via faster-whisper. No API key needed.
"""
import io, os, sys, wave, threading, subprocess, tempfile
import numpy as np
import sounddevice as sd
import pyperclip
from faster_whisper import WhisperModel
from pynput import keyboard

HOTKEY      = keyboard.Key.alt_r   # Right Option — change to taste
SAMPLE_RATE = 16_000
CHANNELS    = 1
MODEL_SIZE  = "base"               # tiny | base | small | medium

print(f"Loading whisper model ({MODEL_SIZE})...")
model   = WhisperModel(MODEL_SIZE, device="auto", compute_type="int8")
print("Ready.")

_active = False
_chunks = []
_lock   = threading.Lock()


def _tone(freq: int):
    t = np.linspace(0, 0.07, int(SAMPLE_RATE * 0.07), endpoint=False)
    sd.play((np.sin(2 * np.pi * freq * t) * 0.25 * 32767).astype(np.int16),
            SAMPLE_RATE, blocking=False)


def _record():
    global _chunks
    _chunks = []
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS, dtype="int16") as s:
        while _active:
            data, _ = s.read(1024)
            _chunks.append(data.copy())


def _finish():
    if not _chunks:
        return

    raw = np.concatenate(_chunks, axis=0)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(raw.tobytes())
    buf.seek(0)

    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(buf.read())
            tmp_path = tmp.name
        segments, _ = model.transcribe(tmp_path, language="en")
        text = " ".join(s.text for s in segments).strip()
    except Exception as e:
        print(f"[error] {e}", file=sys.stderr)
        return
    finally:
        os.unlink(tmp_path)

    if not text:
        return

    pyperclip.copy(text)
    # Paste if a text field is focused, no-op otherwise — clipboard always has it
    subprocess.run(
        ["osascript", "-e",
         'tell application "System Events" to keystroke "v" using command down'],
        capture_output=True,
    )
    print(f"→ {text}")


def on_press(key):
    global _active
    if key != HOTKEY:
        return
    with _lock:
        if _active:
            return
        _active = True
    _tone(600)   # low beep = recording started
    threading.Thread(target=_record, daemon=True).start()


def on_release(key):
    global _active
    if key != HOTKEY:
        return
    with _lock:
        if not _active:
            return
        _active = False
    _tone(900)   # high beep = processing
    threading.Thread(target=_finish, daemon=True).start()


print("mac-whisperer ready — hold right-Option to record")
with keyboard.Listener(on_press=on_press, on_release=on_release) as L:
    L.join()