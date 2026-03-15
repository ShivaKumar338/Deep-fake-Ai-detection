"""Tool system for DeepGuard AI agent."""

from .detectors import (
    detect_audio_deepfake,
    detect_image_deepfake,
    detect_text_deepfake,
    detect_video_deepfake,
)

__all__ = [
    "detect_image_deepfake",
    "detect_video_deepfake",
    "detect_audio_deepfake",
    "detect_text_deepfake",
]
