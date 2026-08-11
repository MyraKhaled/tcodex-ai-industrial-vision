"""
Voice Alert - Tcodex Internship Project
Makes the PC speak when the status becomes CRITICAL, with a cooldown so it
doesn't repeat on every single frame.

The speech itself runs in a background thread - pyttsx3's speak/runAndWait
is BLOCKING, and calling it directly from the camera detection loop would
freeze frame capture (and the live video stream) for the whole duration of
the spoken sentence.
"""

import threading
import time

import pyttsx3

_last_alert_time = 0
_cooldown_seconds = 5  # do not repeat the alert within 5 seconds
_speaking_lock = threading.Lock()


def _speak_in_background(text):
    # A fresh engine instance per call avoids issues with reusing a
    # pyttsx3 engine across threads.
    with _speaking_lock:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()


def speak_alert(status_label):
    global _last_alert_time
    if status_label != "CRITICAL":
        return
    now = time.time()
    if now - _last_alert_time < _cooldown_seconds:
        return
    _last_alert_time = now

    thread = threading.Thread(
        target=_speak_in_background,
        args=("Alerte critique détectée sur la ligne de production",),
        daemon=True,
    )
    thread.start()