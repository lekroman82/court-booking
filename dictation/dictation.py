"""
Voice Dictation RU - Russian voice input (works system-wide)
Hotkey: Ctrl+F9 - start/stop recording
"""

import sys
import os
import re
import time
import json
import threading
import queue
import zipfile
import urllib.request
import numpy as np
import sounddevice as sd
import pyperclip
import pyautogui
import keyboard
import ctypes
import logging
logging.disable(logging.CRITICAL)
os.environ["VOSK_LOG_LEVEL"] = "-1"
from vosk import Model, KaldiRecognizer

user32 = ctypes.windll.user32

# ─── Settings ────────────────────────────────────────────
HOTKEY      = 'ctrl+f9'
SAMPLE_RATE = 16000
MODEL_DIR   = os.path.join(os.path.dirname(__file__), 'vosk-model-ru')
MODEL_URL   = 'https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip'
MODEL_ZIP   = os.path.join(os.path.dirname(__file__), 'vosk-model-small-ru-0.22.zip')
# ─────────────────────────────────────────────────────────


def download_model():
    if os.path.exists(MODEL_DIR):
        return
    print("Downloading Russian speech model (~45 MB)...")
    print("Please wait...")

    def progress(count, block_size, total_size):
        mb_done = count * block_size / 1024 / 1024
        mb_total = total_size / 1024 / 1024
        print(f"\r  {mb_done:.1f} / {mb_total:.1f} MB", end='', flush=True)

    urllib.request.urlretrieve(MODEL_URL, MODEL_ZIP, reporthook=progress)
    print("\nExtracting model...")

    with zipfile.ZipFile(MODEL_ZIP, 'r') as z:
        extract_dir = os.path.dirname(__file__)
        z.extractall(extract_dir)
        extracted = [f for f in os.listdir(extract_dir)
                     if f.startswith('vosk-model') and os.path.isdir(os.path.join(extract_dir, f))]
        if extracted:
            os.rename(os.path.join(extract_dir, extracted[0]), MODEL_DIR)

    os.remove(MODEL_ZIP)
    print("Model ready!")


print("=" * 50)
print("  Voice Dictation RU")
print("  Hotkey: CTRL+F9")
print("=" * 50)

download_model()

print("Loading model...")
model = Model(MODEL_DIR)
recognizer = KaldiRecognizer(model, SAMPLE_RATE)
recognizer_lock = threading.Lock()
print("Model loaded. Ready!")
print(f"\nPress {HOTKEY.upper()} to start recording.")
print("Press it again to stop and insert text.\n")

is_recording = False
live_pasting  = False   # True only while recording is active
stream = None
target_window = None
accumulated_text = []
audio_queue = queue.Queue()
lock = threading.Lock()


def audio_callback(indata, frames, time_info, status):
    if is_recording:
        audio_queue.put((indata * 32767).astype(np.int16).tobytes())


# ─── Spoken punctuation commands ─────────────────────────
# Say these words while dictating to insert punctuation:
#   запятая          →  ,
#   точка            →  .
#   вопросительный знак / знак вопроса  →  ?
#   восклицательный знак                →  !
#   двоеточие        →  :
#   точка с запятой  →  ;
#   многоточие       →  …
#   тире             →  —
#   новая строка     →  (перенос строки)
#   новый абзац      →  (перенос строки)
PUNCT_MAP = [
    # Multi-word first (order matters!)
    ('точка с запятой',    ';'),
    ('знак вопроса',       '?'),
    ('вопросительный знак','?'),
    ('восклицательный знак','!'),
    ('знак восклицания',   '!'),
    ('новый абзац',        '\n'),
    ('новая строка',       '\n'),
    # Single-word
    ('запятая',   ','),
    ('точка',     '.'),
    ('многоточие','…'),
    ('двоеточие', ':'),
    ('тире',      '—'),
    ('дефис',     '-'),
    ('абзац',     '\n'),
]


def apply_spoken_punctuation(text):
    """Replace spoken punctuation words with actual symbols."""
    for spoken, symbol in PUNCT_MAP:
        text = re.sub(spoken, symbol, text, flags=re.IGNORECASE)
    # Remove space before punctuation
    text = re.sub(r'\s+([,\.!?;:])', r'\1', text)
    # Ensure single space after punctuation before next word
    text = re.sub(r'([,\.!?;:])\s*([^\s\d])', r'\1 \2', text)
    # Spaces around dash
    text = re.sub(r'\s*—\s*', ' — ', text)
    # Capitalize letter after sentence-ending punctuation
    text = re.sub(
        r'([\.!?])\s+([а-яёa-z])',
        lambda m: m.group(1) + ' ' + m.group(2).upper(),
        text
    )
    return text.strip()


def format_phrase(text, trailing='. '):
    """Apply punctuation commands, capitalize, add trailing separator."""
    text = apply_spoken_punctuation(text)
    if not text:
        return text
    text = text[0].upper() + text[1:]
    # Don't add trailing period if phrase already ends with punctuation
    if text[-1] not in '.!?,;:…—\n':
        text += trailing
    elif text[-1] not in '\n ':
        text += ' '
    return text


def paste_to_target(text):
    """Switch focus to target window and paste text."""
    if not target_window:
        return
    try:
        fg = user32.GetForegroundWindow()
        tid_fg  = user32.GetWindowThreadProcessId(fg, None)
        tid_tgt = user32.GetWindowThreadProcessId(target_window, None)
        user32.AttachThreadInput(tid_fg, tid_tgt, True)
        user32.SetForegroundWindow(target_window)
        user32.BringWindowToTop(target_window)
        user32.AttachThreadInput(tid_fg, tid_tgt, False)
        time.sleep(0.15)
        pyperclip.copy(text)
        keyboard.send('ctrl+v')
    except Exception as e:
        sys.stdout.write(f"[paste error] {e}\n")
        sys.stdout.flush()


def processing_loop():
    """Separate thread: reads audio queue, feeds to Vosk, pastes phrases in real-time."""
    last_partial = ''
    while True:
        try:
            chunk = audio_queue.get(timeout=0.05)
        except queue.Empty:
            continue

        with recognizer_lock:
            if recognizer.AcceptWaveform(chunk):
                result = json.loads(recognizer.Result())
                phrase = result.get('text', '').strip()
                if phrase:
                    accumulated_text.append(phrase)
                    last_partial = ''
                    print(f"  [+] {phrase}", flush=True)
                    # Paste immediately to target window while recording
                    if live_pasting:
                        paste_to_target(format_phrase(phrase))
            else:
                partial = json.loads(recognizer.PartialResult())
                partial_text = partial.get('partial', '').strip()
                if partial_text and partial_text != last_partial:
                    last_partial = partial_text
                    print(f"  ... {partial_text}", flush=True)


# Start processing thread as daemon (runs forever in background)
proc_thread = threading.Thread(target=processing_loop, daemon=True)
proc_thread.start()


def toggle_recording():
    global is_recording, live_pasting, stream, target_window, accumulated_text

    with lock:
        if not is_recording:
            target_window = user32.GetForegroundWindow()
            accumulated_text = []
            with recognizer_lock:
                recognizer.Reset()
            # Clear leftover audio from previous session
            while not audio_queue.empty():
                audio_queue.get_nowait()
            stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype='float32',
                blocksize=4000,
                callback=audio_callback
            )
            stream.start()
            is_recording  = True
            live_pasting  = True
            sys.stdout.write("Recording... (press Ctrl+F9 to stop)\n")
            sys.stdout.flush()

        else:
            # Stop live pasting first so processing_loop won't paste anymore
            live_pasting  = False
            is_recording  = False
            stream.stop()
            stream.close()

            # Wait for queue to drain and processing_loop to finish current chunk
            time.sleep(0.4)

            # Paste whatever Vosk still has buffered (end of last sentence)
            with recognizer_lock:
                final = json.loads(recognizer.FinalResult())
                final_text = final.get('text', '').strip()
                if final_text:
                    accumulated_text.append(final_text)
                    print(f"  [+] {final_text} (final)", flush=True)
                    paste_to_target(format_phrase(final_text, trailing='.'))

            full_text = ' '.join(accumulated_text).strip()
            if full_text:
                sys.stdout.write(f"\nDone: {full_text}\n\n")
            else:
                sys.stdout.write("\nNothing recognized. Try speaking more clearly.\n\n")
            sys.stdout.flush()


def on_hotkey():
    t = threading.Thread(target=toggle_recording, daemon=True)
    t.start()


keyboard.add_hotkey(HOTKEY, on_hotkey, suppress=False)

try:
    keyboard.wait()
except KeyboardInterrupt:
    print("\nExiting.")
    sys.exit(0)
