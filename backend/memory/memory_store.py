"""Memory store for analysis history using FAISS and JSON."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from uuid import uuid4

import numpy as np

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


def _project_root() -> Path:
    """Get project root directory."""
    return Path(__file__).resolve().parents[3]


class MemoryStore:
    """Vector-based memory store for analysis history."""

    def __init__(self, storage_dir: Optional[Path] = None):
        """
        Initialize memory store.

        Args:
            storage_dir: Directory for storing memory data (default: project_root/data/memory)
        """
        if not FAISS_AVAILABLE:
            raise ImportError("faiss-cpu is required. Install with: pip install faiss-cpu")
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("sentence-transformers is required. Install with: pip install sentence-transformers")

        self.storage_dir = storage_dir or (_project_root() / "data" / "memory")
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.metadata_file = self.storage_dir / "metadata.json"
        self.index_file = self.storage_dir / "index.faiss"

        # Initialize embedding model
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.embedding_dim = self.model.get_sentence_embedding_dimension()

        # Initialize FAISS index
        self.index = faiss.IndexFlatL2(self.embedding_dim)

        # Load existing metadata
        self.metadata: list[dict] = []
        self._load_metadata()

    def _load_metadata(self):
        """Load existing metadata from disk."""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, "r") as f:
                    self.metadata = json.load(f)
            except Exception:
                self.metadata = []

        # Rebuild FAISS index from metadata
        if self.metadata:
            embeddings = []
            for item in self.metadata:
                # Create embedding from analysis summary
                summary = self._create_summary(item)
                embedding = self.model.encode([summary], convert_to_numpy=True).astype(np.float32)
                embeddings.append(embedding[0])

            if embeddings:
                embeddings_array = np.array(embeddings, dtype=np.float32)
                self.index.reset()
                self.index.add(embeddings_array)

    def _save_metadata(self):
        """Save metadata to disk."""
        with open(self.metadata_file, "w") as f:
            json.dump(self.metadata, f, indent=2)

    def _create_summary(self, item: dict) -> str:
        """Create a text summary from analysis item for embedding."""
        parts = [
            f"media_type: {item.get('media_type', 'unknown')}",
            f"prediction: {item.get('prediction', 'unknown')}",
            f"confidence: {item.get('confidence', 0.0)}",
        ]
        artifacts = item.get("artifacts_detected", [])
        if artifacts:
            parts.append(f"artifacts: {', '.join(artifacts)}")
        return " | ".join(parts)

    def store_analysis(
        self,
        analysis_id: str,
        media_type: str,
        prediction: str,
        confidence: float,
        artifacts_detected: list[str],
        analysis_steps: list[str],
        file_metadata: Optional[dict] = None,
    ) -> dict:
        """
        Store an analysis in memory.

        Args:
            analysis_id: Unique identifier for the analysis
            media_type: Type of media (image/video/audio/text)
            prediction: Prediction result (REAL/FAKE)
            confidence: Confidence score
            artifacts_detected: List of detected artifacts
            analysis_steps: List of analysis steps performed
            file_metadata: Optional file metadata (size, name, etc.)

        Returns:
            Stored analysis dictionary
        """
        item = {
            "analysis_id": analysis_id,
            "timestamp": datetime.utcnow().isoformat(),
            "media_type": media_type,
            "prediction": prediction,
            "confidence": confidence,
            "artifacts_detected": artifacts_detected,
            "analysis_steps": analysis_steps,
            "file_metadata": file_metadata or {},
        }

        self.metadata.append(item)

        # Add to FAISS index
        summary = self._create_summary(item)
        embedding = self.model.encode([summary], convert_to_numpy=True).astype(np.float32)
        self.index.add(embedding)

        # Save metadata
        self._save_metadata()

        return item

    def get_analysis(self, analysis_id: str) -> Optional[dict]:
        """Retrieve an analysis by ID."""
        for item in self.metadata:
            if item.get("analysis_id") == analysis_id:
                return item
        return None

    def get_history(self, limit: int = 20) -> list[dict]:
        """
        Get analysis history.

        Args:
            limit: Maximum number of items to return

        Returns:
            List of analysis items, most recent first
        """
        sorted_items = sorted(self.metadata, key=lambda x: x.get("timestamp", ""), reverse=True)
        return sorted_items[:limit]

    def find_similar(self, query_item: dict, top_k: int = 5) -> list[dict]:
        """
        Find similar past analyses.

        Args:
            query_item: Analysis item to find similarities for
            top_k: Number of similar items to return

        Returns:
            List of similar analysis items
        """
        if not self.metadata:
            return []

        # Create query embedding
        summary = self._create_summary(query_item)
        query_embedding = self.model.encode([summary], convert_to_numpy=True).astype(np.float32)

        # Search FAISS index
        distances, indices = self.index.search(query_embedding, min(top_k, len(self.metadata)))

        # Retrieve similar items
        similar = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.metadata):
                item = self.metadata[idx].copy()
                item["similarity_score"] = float(1.0 / (1.0 + dist))
                similar.append(item)

        return similar
