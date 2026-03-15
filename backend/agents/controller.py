"""DeepGuard AI Agent Controller."""

from __future__ import annotations

import mimetypes
from typing import Optional
from uuid import uuid4

from rag.knowledge_base import DeepfakeKnowledgeBase
from memory.memory_store import MemoryStore
from tools.detectors import (
    detect_audio_deepfake,
    detect_image_deepfake,
    detect_text_deepfake,
    detect_video_deepfake,
    ToolResult,
)


class DeepGuardAgent:
    """Autonomous agent for deepfake detection and analysis."""

    def __init__(self):
        """Initialize the agent with RAG and memory systems."""
        self.knowledge_base = DeepfakeKnowledgeBase()
        self.memory = MemoryStore()

    def detect_media_type(self, file_bytes: Optional[bytes] = None, filename: Optional[str] = None, text: Optional[str] = None) -> str:
        """
        Detect media type from input.

        Args:
            file_bytes: File bytes (for image/video/audio)
            filename: Filename with extension
            text: Text content (for text analysis)

        Returns:
            Media type: 'image', 'video', 'audio', or 'text'
        """
        if text is not None:
            return "text"

        if filename:
            mime_type, _ = mimetypes.guess_type(filename)
            if mime_type:
                if mime_type.startswith("image/"):
                    return "image"
                elif mime_type.startswith("video/"):
                    return "video"
                elif mime_type.startswith("audio/"):
                    return "audio"

        # Fallback: check file extension
        if filename:
            ext = filename.lower().split(".")[-1]
            image_exts = {"jpg", "jpeg", "png", "gif", "bmp", "webp"}
            video_exts = {"mp4", "avi", "mov", "mkv", "webm", "flv"}
            audio_exts = {"mp3", "wav", "ogg", "flac", "aac", "m4a"}

            if ext in image_exts:
                return "image"
            elif ext in video_exts:
                return "video"
            elif ext in audio_exts:
                return "audio"

        # Default to image if uncertain
        return "image"

    def decompose_task(self, media_type: str) -> list[str]:
        """
        Decompose analysis task into steps.

        Args:
            media_type: Type of media to analyze

        Returns:
            List of analysis steps
        """
        steps_map = {
            "image": ["media_type_detection", "image_preprocessing", "CNN_inference", "artifact_detection"],
            "video": [
                "media_type_detection",
                "frame_extraction",
                "face_detection",
                "CNN_inference",
                "temporal_verification",
                "artifact_detection",
            ],
            "audio": [
                "media_type_detection",
                "spectrogram_generation",
                "frequency_analysis",
                "CNN_inference",
                "artifact_detection",
            ],
            "text": [
                "media_type_detection",
                "tokenization",
                "LLM_pattern_detection",
                "perplexity_analysis",
                "stylistic_analysis",
                "artifact_detection",
            ],
        }
        return steps_map.get(media_type, ["media_type_detection", "analysis"])

    def select_tool(self, media_type: str):
        """
        Select appropriate detection tool.

        Args:
            media_type: Type of media

        Returns:
            Tool function
        """
        tools = {
            "image": detect_image_deepfake,
            "video": detect_video_deepfake,
            "audio": detect_audio_deepfake,
            "text": detect_text_deepfake,
        }
        return tools.get(media_type)

    def analyze(
        self,
        file_bytes: Optional[bytes] = None,
        text: Optional[str] = None,
        filename: Optional[str] = None,
        media_type: Optional[str] = None,
    ) -> dict:
        """
        Perform complete analysis workflow.

        Args:
            file_bytes: File bytes (for image/video/audio)
            text: Text content (for text analysis)
            filename: Filename with extension
            media_type: Explicit media type (optional, will be detected if not provided)

        Returns:
            Complete analysis report
        """
        # Step 1: Media Detection
        if not media_type:
            media_type = self.detect_media_type(file_bytes=file_bytes, filename=filename, text=text)

        # Step 2: Task Decomposition
        analysis_steps = self.decompose_task(media_type)

        # Step 3: Tool Selection
        tool = self.select_tool(media_type)
        if not tool:
            raise ValueError(f"No tool available for media type: {media_type}")

        # Step 4: Model Execution
        if media_type == "text":
            if not text:
                raise ValueError("Text content is required for text analysis")
            tool_result: ToolResult = tool(text)
        else:
            if not file_bytes:
                raise ValueError(f"File bytes are required for {media_type} analysis")
            tool_result: ToolResult = tool(file_bytes)

        # Step 5: Cross Verification (implicit in tool execution)

        # Step 6: RAG Explanation Generation
        explanation = self.knowledge_base.generate_report_explanation(tool_result.artifacts_detected)

        # Step 7: Generate Report
        analysis_id = str(uuid4())
        report = {
            "analysis_id": analysis_id,
            "media_type": media_type,
            "prediction": tool_result.prediction,
            "confidence": tool_result.confidence,
            "detected_artifacts": tool_result.artifacts_detected,
            "explanation": explanation,
            "analysis_steps": analysis_steps + tool_result.analysis_steps,
        }

        # Step 8: Store in Memory
        file_metadata = {}
        if filename:
            file_metadata["filename"] = filename
        if file_bytes:
            file_metadata["size_bytes"] = len(file_bytes)

        self.memory.store_analysis(
            analysis_id=analysis_id,
            media_type=media_type,
            prediction=tool_result.prediction,
            confidence=tool_result.confidence,
            artifacts_detected=tool_result.artifacts_detected,
            analysis_steps=report["analysis_steps"],
            file_metadata=file_metadata,
        )

        return report
