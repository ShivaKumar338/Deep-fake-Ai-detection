from __future__ import annotations

import math
import os
import tempfile
from typing import List

import numpy as np

from .model_loader import get_model


def _extract_evenly_spaced_indices(total_frames: int, num_frames: int) -> List[int]:
    if total_frames <= 0:
        return [0] * num_frames
    if total_frames == 1:
        return [0] * num_frames

    # Evenly spaced over [0, total_frames-1]
    idxs = np.linspace(0, total_frames - 1, num=num_frames)
    idxs = np.round(idxs).astype(int)
    return idxs.tolist()


def predict_video(file_bytes: bytes) -> tuple[str, float]:
    """
    VIDEO PROCESSING REQUIREMENTS (exact):
    1. Load video using OpenCV
    2. Extract 20 evenly spaced frames from the video
    3. Resize each frame to 128x128
    4. Normalize pixel values by dividing by 255.0
    5. Convert frames to numpy array
    6. Reshape to: (batch_size, 1, 128, 128, 3)
    7. Pass frames to the video_model.h5
    8. Compute predictions for each frame
    9. Average all predictions
    10. Use threshold = 0.2
    """
    import cv2

    # OpenCV VideoCapture needs a file path on many builds; use a temp file.
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        cap = cv2.VideoCapture(tmp_path)
        if not cap.isOpened():
            raise ValueError("Invalid video file or unsupported codec.")

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        indices = _extract_evenly_spaced_indices(total_frames, 20)

        frames: List[np.ndarray] = []

        for idx in indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
            ok, frame = cap.read()
            if not ok or frame is None:
                # If frame read fails, fallback to first frame position
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok2, frame2 = cap.read()
                if not ok2 or frame2 is None:
                    raise ValueError("Could not read frames from the video.")
                frame = frame2

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, (128, 128), interpolation=cv2.INTER_AREA)
            frame = frame.astype(np.float32) / 255.0
            frames.append(frame)

        cap.release()

        frames_np = np.array(frames, dtype=np.float32)  # (20, 128, 128, 3)
        frames_np = frames_np.reshape((frames_np.shape[0], 1, 128, 128, 3))  # (20, 1, 128, 128, 3)

        model = get_model("video")
        preds = model.predict(frames_np, verbose=0)
        preds = np.array(preds).reshape(-1)
        avg = float(np.mean(preds))

        threshold = 0.2
        label = "REAL" if avg >= threshold else "FAKE"
        return label, avg
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass

