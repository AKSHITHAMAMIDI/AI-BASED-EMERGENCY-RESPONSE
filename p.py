"""
AI-Based Emergency Response App
=================================
Main Flask application. Exposes a small REST API plus a web UI that:

  1. Accepts user input as TEXT, VOICE, or an IMAGE of the injury.
  2. Matches it to first-aid instructions (modules/first_aid_kb.py).
  3. Returns instructions as TEXT, AUDIO (TTS), and a link to a
     relevant instructional VIDEO.
  4. Translates everything into the user's chosen language.
  5. Finds nearby hospitals based on GPS coordinates and injury
     severity, and returns GPS navigation links (Google Maps).

Run with:
    python app.py
Then open http://localhost:5000 in a browser.
"""

import os
import uuid
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename

from modules import first_aid_kb, translator, speech_service, image_analysis, hospital_finder

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB upload limit


# --------------------------------------------------------------------------
# Helper
# --------------------------------------------------------------------------
def build_response(injury_key, target_lang="en", generate_audio=True):
    """Build the full multilingual, multi-modal first-aid response payload."""
    entry = first_aid_kb.get_by_key(injury_key)
    translated = translator.translate_dict_fields(entry, target_lang)

    audio_url = None
    if generate_audio:
        speech_text = ". ".join(translated["steps"])
        audio_url = speech_service.text_to_speech(speech_text, lang=target_lang)

    video_search_url = (
        "https://www.youtube.com/results?search_query="
        + entry["video_query"].replace(" ", "+")
    )

    return {
        "injury_key": injury_key,
        "title": translated["title"],
        "severity": entry["severity"],
        "severity_advice": hospital_finder.get_severity_advice(entry["severity"]),
        "steps": translated["steps"],
        "call_emergency_if": translated["call_emergency_if"],
        "audio_url": audio_url,
        "video_url": video_search_url,
        "language": target_lang,
    }


# --------------------------------------------------------------------------
# Web UI
# --------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html", languages=translator.SUPPORTED_LANGUAGES)


# --------------------------------------------------------------------------
# API: Text input -> first aid instructions
# --------------------------------------------------------------------------
@app.route("/api/first-aid/text", methods=["POST"])
def first_aid_from_text():
    data = request.get_json(force=True)
    user_text = data.get("text", "")
    target_lang = data.get("lang", "en")

    if not user_text.strip():
        return jsonify({"error": "No text provided."}), 400

    # Normalize non-English input to English for keyword matching
    english_text = translator.translate_to_english(user_text) if target_lang != "en" else user_text

    injury_key, _ = first_aid_kb.match_injury(english_text)
    response = build_response(injury_key, target_lang)
    return jsonify(response)


# --------------------------------------------------------------------------
# API: Voice input -> transcription -> first aid instructions
# --------------------------------------------------------------------------
@app.route("/api/first-aid/voice", methods=["POST"])
def first_aid_from_voice():
    if "audio" not in request.files:
        return jsonify({"error": "No audio file uploaded."}), 400

    target_lang = request.form.get("lang", "en")
    audio_file = request.files["audio"]

    filename = secure_filename(f"{uuid.uuid4().hex}_{audio_file.filename}")
    filepath = os.path.join(UPLOAD_DIR, filename)
    audio_file.save(filepath)

    stt_lang_map = {"en": "en-US", "hi": "hi-IN", "te": "te-IN", "ta": "ta-IN",
                     "kn": "kn-IN", "es": "es-ES", "fr": "fr-FR", "ar": "ar-SA",
                     "bn": "bn-IN", "zh-CN": "zh-CN"}
    stt_lang = stt_lang_map.get(target_lang, "en-US")

    transcript, error = speech_service.speech_to_text(filepath, language=stt_lang)
    os.remove(filepath)

    if error:
        return jsonify({"error": error}), 422

    english_text = translator.translate_to_english(transcript, source_lang=target_lang) \
        if target_lang != "en" else transcript

    injury_key, _ = first_aid_kb.match_injury(english_text)
    response = build_response(injury_key, target_lang)
    response["transcript"] = transcript
    return jsonify(response)


# --------------------------------------------------------------------------
# API: Image input -> classification -> first aid instructions
# --------------------------------------------------------------------------
@app.route("/api/first-aid/image", methods=["POST"])
def first_aid_from_image():
    if "image" not in request.files:
        return jsonify({"error": "No image file uploaded."}), 400

    target_lang = request.form.get("lang", "en")
    image_file = request.files["image"]

    filename = secure_filename(f"{uuid.uuid4().hex}_{image_file.filename}")
    filepath = os.path.join(UPLOAD_DIR, filename)
    image_file.save(filepath)

    injury_key, confidence, note = image_analysis.classify_image(filepath)
    os.remove(filepath)

    response = build_response(injury_key, target_lang)
    response["image_classification_confidence"] = confidence
    response["image_classification_note"] = note
    return jsonify(response)


# --------------------------------------------------------------------------
# API: Nearby hospitals + GPS navigation
# --------------------------------------------------------------------------
@app.route("/api/hospitals", methods=["POST"])
def nearby_hospitals():
    data = request.get_json(force=True)
    try:
        lat = float(data["lat"])
        lon = float(data["lon"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Valid 'lat' and 'lon' are required."}), 400

    radius_m = int(data.get("radius_m", 8000))
    result = hospital_finder.find_nearby_hospitals(lat, lon, radius_m=radius_m)
    return jsonify(result)


# --------------------------------------------------------------------------
# Serve generated audio files
# --------------------------------------------------------------------------
@app.route("/static/audio/<path:filename>")
def serve_audio(filename):
    return send_from_directory(os.path.join(BASE_DIR, "static", "audio"), filename)


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5000)
