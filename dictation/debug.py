import sys
import traceback

print("Python:", sys.version)
print("Testing imports...")

try:
    from faster_whisper import WhisperModel
    print("OK: faster_whisper imported")
except Exception as e:
    print("FAIL faster_whisper:", e)
    traceback.print_exc()
    sys.exit(1)

try:
    print("Loading model (may download ~500MB on first run)...")
    model = WhisperModel("small", device="cpu", compute_type="int8")
    print("OK: model loaded!")
except Exception as e:
    print("FAIL model load:", e)
    traceback.print_exc()
    sys.exit(1)

try:
    import keyboard
    print("OK: keyboard imported")
    keyboard.add_hotkey("ctrl+f9", lambda: print("hotkey works!"))
    print("OK: hotkey registered")
    print("Press Ctrl+F9 to test, then Ctrl+C to exit...")
    keyboard.wait()
except Exception as e:
    print("FAIL keyboard:", e)
    traceback.print_exc()

input("Press Enter to close...")
