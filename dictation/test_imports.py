import sys
print("Python:", sys.version)

try:
    import sounddevice
    print("OK: sounddevice", sounddevice.__version__)
except Exception as e:
    print("FAIL: sounddevice -", e)

try:
    import numpy
    print("OK: numpy", numpy.__version__)
except Exception as e:
    print("FAIL: numpy -", e)

try:
    import faster_whisper
    print("OK: faster_whisper")
except Exception as e:
    print("FAIL: faster_whisper -", e)

try:
    import keyboard
    print("OK: keyboard")
except Exception as e:
    print("FAIL: keyboard -", e)

try:
    import pyperclip
    print("OK: pyperclip")
except Exception as e:
    print("FAIL: pyperclip -", e)

try:
    import pyautogui
    print("OK: pyautogui")
except Exception as e:
    print("FAIL: pyautogui -", e)

print("\nВсе импорты проверены.")
