"""
Translator module
------------------
Wraps deep-translator's GoogleTranslator to provide simple text
translation for multilingual support (input normalization to English
for matching, and output translation into the user's preferred
language).

If the network / translation API is unavailable, functions fail
gracefully by returning the original text so the app keeps working
offline (English only) instead of crashing.
"""

from functools import lru_cache

try:
    from deep_translator import GoogleTranslator
    _TRANSLATOR_AVAILABLE = True
except ImportError:
    _TRANSLATOR_AVAILABLE = False

# Common languages supported by the UI (ISO 639-1 codes)
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "kn": "Kannada",
    "es": "Spanish",
    "fr": "French",
    "ar": "Arabic",
    "bn": "Bengali",
    "zh-CN": "Chinese (Simplified)",
}


@lru_cache(maxsize=512)
def translate_text(text: str, target_lang: str, source_lang: str = "auto") -> str:
    """Translate `text` into `target_lang`. Falls back to original text on error."""
    if not text or target_lang == "en" and source_lang == "en":
        return text
    if not _TRANSLATOR_AVAILABLE:
        return text
    try:
        return GoogleTranslator(source=source_lang, target=target_lang).translate(text)
    except Exception:
        return text


def translate_to_english(text: str, source_lang: str = "auto") -> str:
    """Normalize any input language to English for keyword matching."""
    return translate_text(text, target_lang="en", source_lang=source_lang)


def translate_steps(steps, target_lang: str):
    """Translate a list of first-aid step strings into the target language."""
    if target_lang == "en":
        return steps
    return [translate_text(step, target_lang) for step in steps]


def translate_dict_fields(entry: dict, target_lang: str) -> dict:
    """Translate the human-readable fields of a first-aid KB entry."""
    if target_lang == "en":
        return entry
    translated = dict(entry)
    translated["title"] = translate_text(entry["title"], target_lang)
    translated["steps"] = translate_steps(entry["steps"], target_lang)
    translated["call_emergency_if"] = translate_steps(entry["call_emergency_if"], target_lang)
    return translated
