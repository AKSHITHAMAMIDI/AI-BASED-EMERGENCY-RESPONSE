"""
Speech Service module
----------------------
Handles:
  - Speech-to-text (STT): converting an uploaded audio file to text
    using the `speech_recognition` library (Google Web Speech API by
    default; swap in an offline engine like Vosk for production/
    no-internet use).
  - Text-to-speech (TTS): converting first-aid instructions into an
    audio file using gTTS, so instructions can be read aloud to the
    user (critical for hands-free / panic situations).
"""

import os
import uuid

try:
    import speech_recognition as sr
    _SR_AVAILABLE = True
except ImportError:
    _SR_AVAILABLE = False

try:
    from gtts import gTTS
    _GTTS_AVAILABLE = True
except ImportError:
    _GTTS_AVAILABLE = False

AUDIO_OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "audio")
os.makedirs(AUDIO_OUTPUT_DIR, exist_ok=True)


def speech_to_text(audio_file_path: str, language: str = "en-US") -> str:
    """
    Convert an audio file (wav/flac preferred) to text.
    Returns an empty string and an error message if recognition fails.
    """
    if not _SR_AVAILABLE:
        return "", "speech_recognition library not installed on server."

    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(audio_file_path) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data, language=language)
        return text, None
    except sr.UnknownValueError:
        return "", "Could not understand the audio. Please speak clearly and try again."
    except sr.RequestError as e:
        return "", f"Speech recognition service error: {e}"
    except Exception as e:
        return "", f"Audio processing error: {e}"


def text_to_speech(text: str, lang: str = "en") -> str:
    """
    Convert text into an mp3 file saved under static/audio and
    return the relative URL path to that file (or None on failure).
    """
    if not _GTTS_AVAILABLE or not text:
        return None
    try:
        filename = f"{uuid.uuid4().hex}.mp3"
        filepath = os.path.join(AUDIO_OUTPUT_DIR, filename)
        tts = gTTS(text=text, lang=lang)
        tts.save(filepath)
        return f"/static/audio/{filename}"
    except Exception:
        return None
