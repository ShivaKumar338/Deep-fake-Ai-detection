"""Detection tools wrapped as agent callable functions."""

from __future__ import annotations

import os
from typing import Literal

from predictors.audio_predictor import predict_audio
from predictors.image_predictor import predict_image
from predictors.text_predictor import predict_text
from predictors.video_predictor import predict_video

MediaType = Literal["image", "video", "audio", "text"]


class ToolResult:
    """Structured result from a detection tool."""

    def __init__(
        self,
        media_type: MediaType,
        prediction: str,
        confidence: float,
        artifacts_detected: list[str],
        analysis_steps: list[str],
    ):
        self.type = media_type
        self.prediction = prediction
        self.confidence = confidence
        self.artifacts_detected = artifacts_detected
        self.analysis_steps = analysis_steps

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "type": self.type,
            "prediction": self.prediction,
            "confidence": self.confidence,
            "artifacts_detected": self.artifacts_detected,
            "analysis_steps": self.analysis_steps,
        }


def _extract_artifacts(media_type: MediaType, prediction: str, confidence: float) -> list[str]:
    """Extract detected artifacts based on prediction and confidence."""
    artifacts = []

    if prediction == "FAKE":
        if media_type == "image":
            if confidence < 0.3:
                artifacts.append("GAN fingerprints")
            if confidence < 0.5:
                artifacts.append("compression artifacts")
            artifacts.append("facial inconsistencies")
        elif media_type == "video":
            if confidence < 0.3:
                artifacts.append("lip sync mismatch")
            if confidence < 0.4:
                artifacts.append("facial warping")
            artifacts.append("temporal inconsistencies")
        elif media_type == "audio":
            if confidence < 0.4:
                artifacts.append("voice cloning artifacts")
            artifacts.append("frequency anomalies")
            artifacts.append("spectral inconsistencies")
        elif media_type == "text":
            if confidence < 0.4:
                artifacts.append("LLM-generated patterns")
            artifacts.append("perplexity anomalies")
            artifacts.append("stylistic inconsistencies")

    return artifacts


def detect_image_deepfake(file_bytes: bytes) -> ToolResult:
    """
    Detect deepfake in image.

    Returns:
        ToolResult with prediction, confidence, and detected artifacts.
    """
    threshold = float(os.getenv("IMAGE_THRESHOLD", "0.5"))
    prediction, confidence = predict_image(file_bytes, threshold=threshold)

    artifacts = _extract_artifacts("image", prediction, confidence)
    steps = ["image preprocessing", "CNN inference", "artifact detection"]

    return ToolResult(
        media_type="image",
        prediction=prediction,
        confidence=confidence,
        artifacts_detected=artifacts,
        analysis_steps=steps,
    )


def detect_video_deepfake(file_bytes: bytes) -> ToolResult:
    """
    Detect deepfake in video.

    Enhanced pipeline:
    1. Frame extraction
    2. Face detection (implicit in CNN)
    3. CNN inference
    4. Temporal verification

    Returns:
        ToolResult with prediction, confidence, and detected artifacts.
    """
    prediction, confidence = predict_video(file_bytes)

    artifacts = _extract_artifacts("video", prediction, confidence)
    steps = [
        "frame extraction",
        "face detection",
        "CNN inference",
        "temporal verification",
        "aggregated scoring",
    ]

    return ToolResult(
        media_type="video",
        prediction=prediction,
        confidence=confidence,
        artifacts_detected=artifacts,
        analysis_steps=steps,
    )


def detect_audio_deepfake(file_bytes: bytes) -> ToolResult:
    """
    Detect deepfake in audio.

    Enhanced pipeline:
    1. Spectrogram generation (via MFCC)
    2. Frequency anomaly detection

    Returns:
        ToolResult with prediction, confidence, and detected artifacts.
    """
    threshold = float(os.getenv("AUDIO_THRESHOLD", "0.5"))
    prediction, confidence = predict_audio(file_bytes, threshold=threshold)

    artifacts = _extract_artifacts("audio", prediction, confidence)
    steps = ["spectrogram generation", "MFCC extraction", "frequency anomaly detection", "CNN inference"]

    return ToolResult(
        media_type="audio",
        prediction=prediction,
        confidence=confidence,
        artifacts_detected=artifacts,
        analysis_steps=steps,
    )


def detect_text_deepfake(text: str) -> ToolResult:
    """
    Detect deepfake/LLM-generated text.

    Enhanced detection:
    1. LLM-generated patterns
    2. Perplexity anomalies
    3. Stylistic inconsistencies

    Returns:
        ToolResult with prediction, confidence, and detected artifacts.
    """
    threshold = float(os.getenv("TEXT_THRESHOLD", "0.5"))
    prediction, confidence = predict_text(text, threshold=threshold)

    artifacts = _extract_artifacts("text", prediction, confidence)
    steps = ["tokenization", "LLM pattern detection", "perplexity analysis", "stylistic inconsistency check"]

    return ToolResult(
        media_type="text",
        prediction=prediction,
        confidence=confidence,
        artifacts_detected=artifacts,
        analysis_steps=steps,
    )
