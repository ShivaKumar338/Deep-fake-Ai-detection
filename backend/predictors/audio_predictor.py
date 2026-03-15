from __future__ import annotations

import os
import tempfile

import numpy as np

from .model_loader import get_model


def preprocess_audio(file_bytes: bytes) -> np.ndarray:
    import librosa

    sr = int(os.getenv("AUDIO_SR", "16000"))
    n_mfcc = int(os.getenv("AUDIO_N_MFCC", "40"))
    max_len = int(os.getenv("AUDIO_MAX_LEN", "130"))

    # librosa.load works best with a path for many formats; use a temp file.
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(file_bytes)
        path = tmp.name

    try:
        y, _sr = librosa.load(path, sr=sr, mono=True)
    finally:
        try:
            os.remove(path)
        except OSError:
            pass

    if y is None or len(y) == 0:
        raise ValueError("Invalid audio file.")

    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)  # (n_mfcc, t)
    mfcc = mfcc.T  # (t, n_mfcc)

    # Pad/truncate time dimension to max_len
    t = mfcc.shape[0]
    if t < max_len:
        pad_width = max_len - t
        mfcc = np.pad(mfcc, ((0, pad_width), (0, 0)), mode="constant")
    else:
        mfcc = mfcc[:max_len, :]

    x = mfcc.astype(np.float32)

    # Try to match common shapes: (1, max_len, n_mfcc) or (1, max_len, n_mfcc, 1)
    model = get_model("audio")
    in_shape = getattr(model, "input_shape", None)
    if in_shape and len(in_shape) == 4:
        x = x.reshape((1, max_len, n_mfcc, 1))
    else:
        x = x.reshape((1, max_len, n_mfcc))
    return x


def predict_audio(file_bytes: bytes, threshold: float = 0.5) -> tuple[str, float]:
    model = get_model("audio")
    x = preprocess_audio(file_bytes)
    y = model.predict(x, verbose=0)
    prob = float(np.array(y).reshape(-1)[0])
    label = "REAL" if prob >= threshold else "FAKE"
    return label, prob

