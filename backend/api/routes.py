"""API routes for agent endpoints."""

from __future__ import annotations

import os
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile, Form
from pydantic import BaseModel

from agents.controller import DeepGuardAgent
from memory.memory_store import MemoryStore

router = APIRouter(prefix="/api", tags=["agent"])

# Initialize agent and memory (singleton pattern)
_agent: Optional[DeepGuardAgent] = None
_memory: Optional[MemoryStore] = None


def get_agent() -> DeepGuardAgent:
    """Get or create agent instance."""
    global _agent
    if _agent is None:
        _agent = DeepGuardAgent()
    return _agent


def get_memory() -> MemoryStore:
    """Get or create memory instance."""
    global _memory
    if _memory is None:
        _memory = MemoryStore()
    return _memory


class AnalyzeRequest(BaseModel):
    """Request model for analyze endpoint."""

    media_type: Optional[str] = None
    analysis_id: Optional[str] = None
    text: Optional[str] = None


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a file and return an analysis ID.

    This endpoint registers the file and returns an ID that can be used
    with the /analyze endpoint.
    """
    try:
        data = await file.read()
        analysis_id = str(uuid4())

        # Store file metadata (in a real system, you'd store the file)
        # For now, we'll just return the ID
        return {
            "analysis_id": analysis_id,
            "filename": file.filename,
            "size_bytes": len(data),
            "content_type": file.content_type,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/analyze")
async def analyze_media(
    payload: str = Form(...),
    file: Optional[UploadFile] = File(None),
):
    """
    Analyze media using the DeepGuard AI agent.

    Accepts either:
    - File upload (image/video/audio)
    - Text content (for text analysis)
    """
    import json

    try:
        # Parse payload
        payload_dict = json.loads(payload)
        media_type = payload_dict.get("media_type")
        text = payload_dict.get("text")
        analysis_id = payload_dict.get("analysis_id")

        # Get agent
        agent = get_agent()

        # Read file if provided
        file_bytes = None
        filename = None
        if file:
            file_bytes = await file.read()
            filename = file.filename

        # Perform analysis
        report = agent.analyze(
            file_bytes=file_bytes,
            text=text,
            filename=filename,
            media_type=media_type,
        )

        return {
            "analysis_id": report["analysis_id"],
            "status": "completed",
            "report": report,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/report/{analysis_id}")
async def get_report(analysis_id: str):
    """Retrieve analysis report by ID."""
    try:
        memory = get_memory()
        analysis = memory.get_analysis(analysis_id)

        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")

        # Format as report
        return {
            "analysis_id": analysis["analysis_id"],
            "media_type": analysis["media_type"],
            "prediction": analysis["prediction"],
            "confidence": analysis["confidence"],
            "detected_artifacts": analysis["artifacts_detected"],
            "analysis_steps": analysis["analysis_steps"],
            "timestamp": analysis["timestamp"],
            "file_metadata": analysis.get("file_metadata", {}),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve report: {str(e)}")


@router.get("/history")
async def get_history(limit: int = 20):
    """Get analysis history."""
    try:
        memory = get_memory()
        history = memory.get_history(limit=limit)

        # Format history items
        return {
            "count": len(history),
            "items": [
                {
                    "analysis_id": item["analysis_id"],
                    "timestamp": item["timestamp"],
                    "media_type": item["media_type"],
                    "prediction": item["prediction"],
                    "confidence": item["confidence"],
                    "artifacts_detected": item["artifacts_detected"],
                }
                for item in history
            ],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "DeepGuard AI Agent"}
