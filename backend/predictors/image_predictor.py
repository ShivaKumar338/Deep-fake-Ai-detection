from __future__ import annotations

import io

import numpy as np

from .model_loader import get_model


def preprocess_image(file_bytes: bytes) -> np.ndarray:
    # Prefer cv2 decoding (robust, no PIL dependency)
    import cv2

    arr = np.frombuffer(file_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Invalid image file.")

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_AREA)
    img = img.astype(np.float32) / 255.0
    img = np.expand_dims(img, axis=0)  # (1, 128, 128, 3)
    return img


def predict_image(file_bytes: bytes, threshold: float = 0.5) -> tuple[str, float]:
    model = get_model("image")
    x = preprocess_image(file_bytes)

    y = model.predict(x, verbose=0)
    prob = float(np.array(y).reshape(-1)[0])
    label = "REAL" if prob >= threshold else "FAKE"
    return label, prob

