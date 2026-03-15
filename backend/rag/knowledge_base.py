"""Knowledge base for deepfake artifact explanations using FAISS."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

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


class DeepfakeKnowledgeBase:
    """FAISS-based knowledge base for deepfake explanations."""

    def __init__(self, embedding_model: Optional[str] = None):
        """
        Initialize knowledge base.

        Args:
            embedding_model: Sentence transformer model name (default: 'all-MiniLM-L6-v2')
        """
        if not FAISS_AVAILABLE:
            raise ImportError("faiss-cpu is required. Install with: pip install faiss-cpu")
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("sentence-transformers is required. Install with: pip install sentence-transformers")

        self.embedding_model_name = embedding_model or "all-MiniLM-L6-v2"
        self.model = SentenceTransformer(self.embedding_model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()

        # Initialize FAISS index
        self.index = faiss.IndexFlatL2(self.embedding_dim)

        # Knowledge base content
        self.knowledge_items: list[dict] = []
        self._initialize_knowledge_base()

    def _initialize_knowledge_base(self):
        """Initialize knowledge base with deepfake artifact explanations."""
        knowledge = [
            {
                "artifact": "GAN fingerprints",
                "explanation": (
                    "GAN fingerprints are subtle patterns left by Generative Adversarial Networks during image generation. "
                    "These include checkerboard patterns, color inconsistencies, and unnatural textures that are "
                    "characteristic of GAN-generated content."
                ),
            },
            {
                "artifact": "compression artifacts",
                "explanation": (
                    "Compression artifacts occur when deepfake images are compressed and decompressed, creating "
                    "blocking effects, ringing artifacts, or quantization errors that differ from natural compression patterns."
                ),
            },
            {
                "artifact": "facial inconsistencies",
                "explanation": (
                    "Facial inconsistencies include unnatural skin textures, mismatched lighting, asymmetric features, "
                    "or blending artifacts around facial boundaries that indicate manipulation."
                ),
            },
            {
                "artifact": "lip sync mismatch",
                "explanation": (
                    "Lip sync mismatch occurs when the movement of lips does not match the audio track. This is a "
                    "common artifact in deepfake videos where audio replacement or face swapping has been performed."
                ),
            },
            {
                "artifact": "facial warping",
                "explanation": (
                    "Facial warping refers to unnatural distortions in facial features, such as stretched or compressed "
                    "regions, that occur during face swapping or manipulation processes."
                ),
            },
            {
                "artifact": "temporal inconsistencies",
                "explanation": (
                    "Temporal inconsistencies are frame-to-frame variations that appear unnatural, such as sudden "
                    "changes in facial features, lighting, or background that don't follow natural motion patterns."
                ),
            },
            {
                "artifact": "voice cloning artifacts",
                "explanation": (
                    "Voice cloning artifacts include unnatural pauses, robotic tones, inconsistent prosody, or spectral "
                    "anomalies that indicate synthetic voice generation."
                ),
            },
            {
                "artifact": "frequency anomalies",
                "explanation": (
                    "Frequency anomalies in audio deepfakes include unnatural harmonics, missing frequency components, "
                    "or spectral patterns that differ from natural human speech."
                ),
            },
            {
                "artifact": "spectral inconsistencies",
                "explanation": (
                    "Spectral inconsistencies refer to irregularities in the frequency domain representation of audio, "
                    "such as abrupt changes in spectral energy or unnatural formant patterns."
                ),
            },
            {
                "artifact": "LLM-generated patterns",
                "explanation": (
                    "LLM-generated text often exhibits patterns such as repetitive phrases, overly formal language, "
                    "lack of personal voice, or consistent sentence structures that differ from human writing."
                ),
            },
            {
                "artifact": "perplexity anomalies",
                "explanation": (
                    "Perplexity anomalies occur when text has unusually low or high perplexity scores, indicating "
                    "that the text may be generated by a language model rather than written by a human."
                ),
            },
            {
                "artifact": "stylistic inconsistencies",
                "explanation": (
                    "Stylistic inconsistencies include sudden changes in writing style, vocabulary, or tone within "
                    "a text that suggest different parts were generated or modified by different models or processes."
                ),
            },
        ]

        # Store knowledge items
        self.knowledge_items = knowledge

        # Generate embeddings and build FAISS index
        texts = [item["artifact"] + ": " + item["explanation"] for item in knowledge]
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        self.index.add(embeddings.astype(np.float32))

    def retrieve_explanations(self, artifacts: list[str], top_k: int = 3) -> list[dict]:
        """
        Retrieve explanations for detected artifacts.

        Args:
            artifacts: List of artifact names
            top_k: Number of top explanations to retrieve per artifact

        Returns:
            List of explanation dictionaries
        """
        if not artifacts:
            return []

        explanations = []
        seen = set()

        for artifact in artifacts:
            # Generate query embedding
            query_text = artifact.lower()
            query_embedding = self.model.encode([query_text], convert_to_numpy=True).astype(np.float32)

            # Search FAISS index
            distances, indices = self.index.search(query_embedding, top_k)

            # Retrieve explanations
            for dist, idx in zip(distances[0], indices[0]):
                item = self.knowledge_items[idx]
                key = item["artifact"]
                if key not in seen:
                    explanations.append(
                        {
                            "artifact": item["artifact"],
                            "explanation": item["explanation"],
                            "relevance_score": float(1.0 / (1.0 + dist)),  # Convert distance to similarity
                        }
                    )
                    seen.add(key)

        return explanations

    def generate_report_explanation(self, artifacts: list[str]) -> str:
        """
        Generate a human-readable explanation for detected artifacts.

        Args:
            artifacts: List of detected artifacts

        Returns:
            Human-readable explanation text
        """
        if not artifacts:
            return "No specific artifacts were detected. The content appears to be authentic."

        explanations = self.retrieve_explanations(artifacts, top_k=2)

        if not explanations:
            return (
                f"The analysis detected the following artifacts: {', '.join(artifacts)}. "
                "These may indicate potential manipulation or synthetic generation."
            )

        parts = ["Analysis detected the following artifacts:"]
        for exp in explanations:
            parts.append(f"\n• {exp['artifact']}: {exp['explanation']}")

        return "".join(parts)
