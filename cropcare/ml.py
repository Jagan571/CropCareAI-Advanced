"""Local Keras leaf disease classifier."""

from functools import lru_cache
import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from django.conf import settings

logger = logging.getLogger(__name__)

MODEL_DIR = Path(settings.BASE_DIR) / "models"
LOW_CONFIDENCE_THRESHOLD = 60.0


@lru_cache(maxsize=1)
def load_classifier():
    start = time.perf_counter()

    print("[ML] Loading TensorFlow...", flush=True)
    import tensorflow as tf

    print("[ML] Loading labels...", flush=True)

    labels = json.loads(
        (MODEL_DIR / "labels.json").read_text(encoding="utf-8")
    )

    print("[ML] Loading Keras model...", flush=True)

    model = tf.keras.models.load_model(
        str(MODEL_DIR / "leaf.keras"),
        compile=False
    )

    print(
        f"[ML] Model loaded in {time.perf_counter() - start:.2f}s",
        flush=True
    )

    return model, labels


def _run_model(image_file) -> Optional[Tuple[Any, List[str]]]:

    if not (MODEL_DIR / "leaf.keras").exists():
        return None

    if not (MODEL_DIR / "labels.json").exists():
        return None

    import numpy as np
    from PIL import Image, ImageOps

    start = time.perf_counter()

    model, labels = load_classifier()

    print("[ML] Preparing image...", flush=True)

    if hasattr(image_file, "seek"):
        image_file.seek(0)

    with Image.open(image_file) as im:
        im = ImageOps.exif_transpose(im)
        im = im.convert("RGB")
        im = im.resize((224, 224))

        x = np.asarray(im, dtype="float32")[None, ...]

    print("[ML] Running prediction...", flush=True)

    prediction = model(x, training=False)
    scores = prediction.numpy()[0]

    print(
        f"[ML] Prediction completed in "
        f"{time.perf_counter() - start:.2f}s",
        flush=True
    )

    return scores, labels


def predict(image_file) -> Optional[Tuple[str, float]]:

    result = _run_model(image_file)

    if result is None:
        return None

    import numpy as np

    scores, labels = result
    index = int(np.argmax(scores))

    if index >= len(labels):
        return None

    return labels[index], float(scores[index] * 100.0)


def predict_detailed(
    image_file,
    top_k: int = 3
) -> Optional[Dict[str, Any]]:

    result = _run_model(image_file)

    if result is None:
        return None

    import numpy as np

    scores, labels = result

    order = np.argsort(scores)[::-1][
        :max(1, min(top_k, len(labels)))
    ]

    top_idx = int(order[0])
    confidence = float(scores[top_idx] * 100.0)

    return {
        "label": labels[top_idx],
        "confidence": confidence,
        "is_uncertain": confidence < LOW_CONFIDENCE_THRESHOLD,
        "top_k": [
            {
                "label": labels[int(i)],
                "confidence": round(
                    float(scores[int(i)] * 100.0), 1
                )
            }
            for i in order
        ],
    }