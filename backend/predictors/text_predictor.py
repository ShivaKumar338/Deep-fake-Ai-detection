from __future__ import annotations

import os

import numpy as np
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.preprocessing.text import Tokenizer

from .model_loader import get_model


def preprocess_text(text: str) -> np.ndarray:
    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    vocab_size = int(os.getenv("TEXT_VOCAB_SIZE", "20000"))
    max_len = int(os.getenv("TEXT_MAX_LEN", "100"))

    # NOTE: For best accuracy, this should use the SAME tokenizer used in training.
    # This default tokenizer is provided as a generic baseline.
    tok = Tokenizer(num_words=vocab_size, oov_token="<OOV>")
    tok.fit_on_texts([text])
    seq = tok.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=max_len, padding="post", truncating="post")
    return padded.astype(np.int32)


def predict_text(text: str, threshold: float = 0.5) -> tuple[str, float]:
    model = get_model("text")
    x = preprocess_text(text)
    y = model.predict(x, verbose=0)
    prob = float(np.array(y).reshape(-1)[0])
    label = "REAL" if prob >= threshold else "FAKE"
    return label, prob

