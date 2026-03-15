from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from tensorflow.keras.models import load_model

ModelKind = Literal["image", "video", "audio", "text"]


def _project_root() -> Path:
    # backend/ -> project root
    return Path(__file__).resolve().parents[2]


def model_path(kind: ModelKind) -> Path:
    root = _project_root()
    models_dir = Path(os.getenv("MODELS_DIR", root / "models"))
    filename = f"{kind}_model.h5"
    return models_dir / filename


@lru_cache(maxsize=8)
def get_model(kind: ModelKind):
    path = model_path(kind)
    if not path.exists():
        raise FileNotFoundError(f"Model file not found: {path}")
    return load_model(str(path))

