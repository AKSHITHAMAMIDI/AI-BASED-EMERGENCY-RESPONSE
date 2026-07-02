"""
First Aid Knowledge Base
------------------------
A rule-based knowledge base mapping injury/emergency keywords to
structured first-aid instructions (steps, severity, warnings, and a
YouTube search query used to surface a relevant instructional video).

This is intentionally a plain Python dictionary so it is easy to:
  - extend with new conditions,
  - swap out later for a database or a trained NLP classifier,
  - translate into other languages via modules/translator.py
"""

FIRST_AID_DB = {
    "burn": {
        "title": "Burn Injury",
        "severity": "moderate",
        "keywords": ["burn", "scald", "fire injury", "hot water", "burnt skin"],
        "steps": [
            "Move away from the source of the burn immediately.",
            "Cool the burn under cool (not ice-cold) running water for 10-20 minutes.",
            "Remove any tight clothing or jewelry near the burn before it swells.",
            "Do NOT apply ice, butter, oil, or toothpaste to the burn.",
            "Cover loosely with a sterile, non-stick dressing or clean cloth.",
            "Give paracetamol for pain if available and not contraindicated.",
            "Seek emergency care immediately if the burn is larger than the palm, "
            "on the face/hands/genitals, or if the skin is charred/white.",
        ],
        "call_emergency_if": [
            "Burn is deep, white/charred, or larger than the person's palm",
            "Burn is on face, hands, feet, groin, or major joints",
            "Person shows signs of shock (pale, rapid pulse, confusion)",
        ],
        "video_query": "how to treat a burn first aid",
    },
    "bleeding": {
        "title": "Severe Bleeding / Cut",
        "severity": "high",
        "keywords": ["bleeding", "cut", "wound", "laceration", "stab", "blood loss"],
        "steps": [
            "Ensure your own safety first (gloves if available).",
            "Apply firm, direct pressure on the wound with a clean cloth or bandage.",
            "Keep applying pressure continuously; do not repeatedly check the wound.",
            "If blood soaks through, add another layer on top - do not remove the first.",
            "Elevate the injured area above heart level if possible.",
            "Once bleeding slows, secure the dressing firmly with a bandage.",
            "Watch for signs of shock: pale skin, rapid breathing, weakness.",
        ],
        "call_emergency_if": [
            "Bleeding does not stop after 10 minutes of firm pressure",
            "Wound is deep, gaping, or from a major artery (spurting blood)",
            "Object is embedded in the wound (do NOT remove it)",
        ],
        "video_query": "how to stop severe bleeding first aid",
    },
    "fracture": {
        "title": "Suspected Fracture / Broken Bone",
        "severity": "high",
        "keywords": ["fracture", "broken bone", "broken leg", "broken arm", "bone injury"],
        "steps": [
            "Keep the person still; do not move the injured limb unnecessarily.",
            "Immobilize the area using a splint (rolled newspaper, board, or cloth).",
            "Support the joints above and below the injury while splinting.",
            "Apply a cold pack wrapped in cloth to reduce swelling (20 min on/off).",
            "Do NOT try to realign or push a protruding bone back in.",
            "Treat for shock: lay the person down, keep them warm.",
        ],
        "call_emergency_if": [
            "Bone is visibly deformed or protruding through skin",
            "Person cannot feel or move the limb, or it looks blue/pale",
            "Suspected fracture of the spine, neck, hip, or skull (do not move the person)",
        ],
        "video_query": "how to splint a broken bone first aid",
    },
    "burn_chemical": {
        "title": "Chemical Burn",
        "severity": "high",
        "keywords": ["chemical burn", "acid burn", "chemical exposure"],
        "steps": [
            "Remove contaminated clothing/jewelry, avoiding contact with the chemical.",
            "Flush the area with large amounts of cool running water for 20+ minutes.",
            "Do not try to neutralize the chemical yourself.",
            "Cover loosely with a clean, dry dressing.",
        ],
        "call_emergency_if": ["Any chemical burn to eyes, face, or large body area"],
        "video_query": "chemical burn first aid treatment",
    },
    "choking": {
        "title": "Choking",
        "severity": "critical",
        "keywords": ["choking", "can't breathe", "airway blocked", "food stuck"],
        "steps": [
            "Ask 'Are you choking?' - if they can cough/speak, encourage coughing.",
            "If they cannot breathe/speak/cough: give 5 back blows between shoulder blades.",
            "Follow with 5 abdominal thrusts (Heimlich maneuver).",
            "Alternate 5 back blows and 5 abdominal thrusts until object is dislodged.",
            "If the person becomes unconscious, begin CPR and call emergency services.",
        ],
        "call_emergency_if": [
            "Object does not dislodge after repeated cycles",
            "Person turns blue or loses consciousness",
        ],
        "video_query": "heimlich maneuver choking first aid",
    },
    "cardiac_arrest": {
        "title": "Cardiac Arrest / Not Breathing",
        "severity": "critical",
        "keywords": ["heart attack", "not breathing", "cardiac arrest", "collapsed", "no pulse"],
        "steps": [
            "Call emergency services immediately (or have someone else call).",
            "Check responsiveness and breathing (look, listen, feel for 10 seconds).",
            "If not breathing normally, begin CPR: 30 chest compressions (~5cm deep, 100-120/min).",
            "Give 2 rescue breaths after every 30 compressions if trained to do so.",
            "Continue CPR cycles until emergency help arrives or person responds.",
            "Use an AED (automated defibrillator) immediately if one is available.",
        ],
        "call_emergency_if": ["Always - this is a life-threatening emergency"],
        "video_query": "how to perform CPR step by step",
    },
    "burn_minor": {
        "title": "Minor Burn",
        "severity": "low",
        "keywords": ["minor burn", "small burn", "finger burn"],
        "steps": [
            "Cool under running water for 10-20 minutes.",
            "Cover with a clean, non-stick dressing.",
            "Take an over-the-counter pain reliever if needed.",
        ],
        "call_emergency_if": ["Burn worsens, blisters heavily, or shows signs of infection"],
        "video_query": "minor burn first aid",
    },
    "snake_bite": {
        "title": "Snake Bite",
        "severity": "critical",
        "keywords": ["snake bite", "snakebite", "bitten by snake"],
        "steps": [
            "Keep the person calm and still to slow venom spread.",
            "Keep the bitten limb below heart level, immobilized.",
            "Remove tight clothing/jewelry near the bite before swelling starts.",
            "Do NOT cut the wound, suck out venom, or apply a tourniquet.",
            "Note the snake's appearance if safely possible (do not chase it).",
            "Get to a hospital immediately for anti-venom.",
        ],
        "call_emergency_if": ["Always - snake bites require urgent medical care"],
        "video_query": "snake bite first aid treatment",
    },
    "burn_eye": {
        "title": "Eye Injury",
        "severity": "high",
        "keywords": ["eye injury", "eye burn", "something in eye", "eye pain"],
        "steps": [
            "Do not rub the eye.",
            "Flush gently with clean, lukewarm water for 15-20 minutes.",
            "Do not attempt to remove embedded objects.",
            "Cover both eyes lightly with a clean cloth to reduce movement.",
        ],
        "call_emergency_if": ["Any penetrating injury, chemical exposure, or vision loss"],
        "video_query": "eye injury first aid",
    },
    "unconscious": {
        "title": "Unconsciousness / Fainting",
        "severity": "high",
        "keywords": ["unconscious", "fainted", "passed out", "not responding"],
        "steps": [
            "Check for breathing and responsiveness.",
            "If breathing normally, place in the recovery position (on their side).",
            "Loosen tight clothing around the neck.",
            "Do not give food or water.",
            "Monitor breathing continuously until help arrives.",
        ],
        "call_emergency_if": [
            "Person does not regain consciousness within 1 minute",
            "Breathing is abnormal or absent",
        ],
        "video_query": "recovery position first aid unconscious",
    },
    "burn_default": {
        "title": "General Injury",
        "severity": "moderate",
        "keywords": [],
        "steps": [
            "Ensure the scene is safe before approaching.",
            "Check responsiveness, breathing, and for visible injuries.",
            "Call local emergency services for professional guidance.",
            "Keep the person calm, still, and warm while waiting for help.",
            "Do not give food or water unless instructed by a professional.",
        ],
        "call_emergency_if": ["When in doubt, always seek professional medical help"],
        "video_query": "basic first aid emergency response",
    },
}


def match_injury(user_text: str):
    """
    Very simple keyword matcher. Returns the best-matching injury key
    from FIRST_AID_DB based on keyword overlap with the input text.
    In production this should be replaced with an NLP intent classifier
    (e.g. a fine-tuned transformer or embedding similarity search).
    """
    text = (user_text or "").lower()
    best_key, best_score = None, 0

    for key, entry in FIRST_AID_DB.items():
        score = sum(1 for kw in entry["keywords"] if kw in text)
        if score > best_score:
            best_score = score
            best_key = key

    if best_key is None:
        best_key = "burn_default"

    return best_key, FIRST_AID_DB[best_key]


def get_by_key(key: str):
    return FIRST_AID_DB.get(key, FIRST_AID_DB["burn_default"])
