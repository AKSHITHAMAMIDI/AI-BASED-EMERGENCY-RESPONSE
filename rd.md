# AI-Based Emergency Response App (Python / Flask)

A multilingual, multi-modal emergency first-aid assistant. Users describe
an emergency via **text, voice, or a photo**, and the app returns
step-by-step first-aid instructions as **text, audio, and a linked video**,
translated into their chosen language — plus a list of **nearby hospitals
with GPS navigation links**.

## Features

| Feature | How it works |
|---|---|
| Text input | Keyword-matched against a first-aid knowledge base |
| Voice input | Speech-to-text (Google Speech API via `speech_recognition`) |
| Image input | Injury photo classification (pluggable, ships with a demo heuristic) |
| Multilingual | `deep-translator` translates input & output (10 languages included) |
| Audio output | `gTTS` reads instructions aloud (hands-free use) |
| Video guidance | Auto-generated YouTube search link per injury type |
| Hospital finder | OpenStreetMap Overpass API, sorted by distance |
| GPS navigation | One-tap Google Maps driving directions |

## Project Structure

```
emergency_app/
├── app.py                     # Flask app & REST API routes
├── requirements.txt
├── modules/
│   ├── first_aid_kb.py        # First-aid knowledge base + keyword matcher
│   ├── translator.py          # Multilingual translation wrapper
│   ├── speech_service.py      # Speech-to-text & text-to-speech
│   ├── image_analysis.py      # Injury image classification (pluggable)
│   └── hospital_finder.py     # Nearby hospital search + navigation links
├── templates/
│   └── index.html             # Web UI (text/voice/image tabs, results, map)
├── static/
│   ├── style.css
│   └── audio/                 # Generated TTS audio files (runtime)
└── uploads/                   # Temporary storage for uploaded audio/images
```

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open **http://localhost:5000** in a browser. Voice recording requires
HTTPS or `localhost` (browser microphone permission policy) and GPS
lookup requires the browser's location permission.

## API Endpoints

| Method | Route | Purpose |
|---|---|---|
| POST | `/api/first-aid/text` | `{text, lang}` → instructions |
| POST | `/api/first-aid/voice` | multipart `audio` file + `lang` → transcript + instructions |
| POST | `/api/first-aid/image` | multipart `image` file + `lang` → classification + instructions |
| POST | `/api/hospitals` | `{lat, lon, radius_m}` → nearby hospitals + nav links |

Example:
```bash
curl -X POST http://localhost:5000/api/first-aid/text \
  -H "Content-Type: application/json" \
  -d '{"text": "my hand is bleeding badly", "lang": "en"}'
```

## Production Notes / Next Steps

This is a functional prototype. Before real-world/clinical deployment:

1. **Image classification** — `modules/image_analysis.py` ships with a
   simple color-based heuristic so the pipeline runs end-to-end without
   a GPU or trained model. Replace `classify_image()` with a real
   CNN (e.g. MobileNetV2/EfficientNet fine-tuned on a licensed,
   clinically-labeled injury dataset).
2. **Injury matching** — `first_aid_kb.match_injury()` uses keyword
   matching. For better accuracy, swap in an NLP intent classifier
   (e.g. embeddings + similarity search, or a fine-tuned small
   transformer), and expand `FIRST_AID_DB` with more conditions,
   reviewed by medical professionals.
3. **Hospital data** — uses the free OpenStreetMap Overpass API (no
   key needed). For richer data (live bed availability, specialty
   trauma/burn units, ratings), integrate the Google Places API or a
   national hospital directory / health-system API.
4. **Offline support** — for areas with poor connectivity, consider
   an offline STT engine (e.g. Vosk) and caching the knowledge base
   and instructional videos locally.
5. **Medical/legal review** — all first-aid content must be reviewed
   and approved by qualified medical professionals before production
   use, and the app should clearly state it is not a substitute for
   professional emergency services (always advise calling local
   emergency numbers for critical situations).
6. **Deployment** — the Flask dev server (`app.run`) is for
   development only. Use a production WSGI server (e.g. Gunicorn +
   Nginx) and HTTPS for camera/microphone/location permissions to work
   in browsers.

## Tech Stack

- **Backend**: Flask (Python)
- **Speech**: SpeechRecognition, gTTS
- **Translation**: deep-translator (Google Translate backend)
- **Image handling**: Pillow, NumPy
- **Hospital data**: OpenStreetMap Overpass API + geodesic distance (Haversine)
- **Frontend**: Vanilla HTML/CSS/JS (Web Speech / MediaRecorder / Geolocation APIs)
