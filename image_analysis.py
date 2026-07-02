"""
Image Analysis module
-----------------------
Classifies an uploaded injury photo into one of the categories in
first_aid_kb.FIRST_AID_DB.

PRODUCTION NOTE:
For a real deployment, replace `classify_image()` with a proper
image classifier - e.g. a MobileNetV2/EfficientNet model fine-tuned
on a labeled injury-image dataset (burns, cuts, fractures, bites...),
served via TensorFlow/PyTorch. Training such a model requires a
licensed medical image dataset and clinical validation, which is
outside the scope of this codebase.

To keep this project fully runnable out-of-the-box without a large
trained model or GPU, this module ships with:
  1. An interface (`classify_image`) that a real model can drop into.
  2. A lightweight heuristic fallback based on color analysis
     (e.g. dominant red/dark-red regions suggest bleeding, bright red
     + shiny texture suggests burns) purely so the pipeline is
     end-to-end functional. This heuristic is NOT medically reliable
     and should be clearly labeled as such in the UI.
"""

from PIL import Image
import numpy as np

# Map heuristic "signals" to first_aid_kb keys
HEURISTIC_LABELS = ["bleeding", "burn", "fracture", "burn_default"]


def _color_heuristic(image: Image.Image) -> str:
    """
    Extremely simple placeholder heuristic based on average color.
    This exists ONLY so the demo pipeline is end-to-end functional
    without requiring a trained model / GPU / internet download.
    Replace with a real classifier for any real-world use.
    """
    img = image.convert("RGB").resize((100, 100))
    arr = np.array(img).astype(float)

    r, g, b = arr[:, :, 0].mean(), arr[:, :, 1].mean(), arr[:, :, 2].mean()
    redness = r - (g + b) / 2

    if redness > 40 and r > 120:
        return "bleeding"
    elif redness > 15 and r > 150:
        return "burn"
    else:
        return "burn_default"


def classify_image(image_path: str):
    """
    Returns (injury_key, confidence, note) for the given image path.
    `note` explains the classification method used, for transparency.
    """
    try:
        image = Image.open(image_path)
    except Exception as e:
        return "burn_default", 0.0, f"Could not read image: {e}"

    label = _color_heuristic(image)
    confidence = 0.4  # Low confidence by design - this is a heuristic, not an ML model

    note = (
        "Classified using a lightweight color heuristic (demo mode). "
        "For clinically reliable image-based diagnosis, integrate a "
        "trained medical image classification model."
    )
    return label, confidence, note
