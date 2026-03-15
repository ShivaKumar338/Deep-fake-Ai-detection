# DeepGuard AI - Architecture Proposal

## System Overview

**DeepGuard AI** transforms the existing deepfake detection system into an **Autonomous AI Agent** that intelligently analyzes media, maintains context, and generates comprehensive reports.

---

## Architecture Layers

### 1. **Agent Controller Layer** (`backend/agents/`)
- **Purpose**: Orchestrates the entire analysis workflow
- **Framework**: LangGraph (lightweight, state-based workflow)
- **Components**:
  - `controller.py`: Main agent orchestrator
  - `workflow.py`: LangGraph state machine definition
  - `state.py`: Agent state management

**Workflow Steps**:
1. **Media Detection**: Identify media type (image/video/audio/text)
2. **Task Decomposition**: Break down into analysis steps
3. **Tool Selection**: Choose appropriate detection tools
4. **Model Execution**: Run detection models
5. **Cross Verification**: Validate results across multiple checks
6. **RAG Retrieval**: Fetch relevant explanations
7. **Report Generation**: Compile final structured report

---

### 2. **Tool System** (`backend/tools/`)
- **Purpose**: Wrap existing predictors as callable agent tools
- **Components**:
  - `detectors.py`: Tool wrappers for each modality
  - `base_tool.py`: Abstract base class for tools

**Tools**:
- `detect_image_deepfake(file_bytes) -> ToolResult`
- `detect_video_deepfake(file_bytes) -> ToolResult`
- `detect_audio_deepfake(file_bytes) -> ToolResult`
- `detect_text_deepfake(text) -> ToolResult`

**ToolResult Structure**:
```python
{
    "type": "video",
    "prediction": "fake",  # or "real"
    "confidence": 0.92,
    "artifacts_detected": ["lip sync mismatch", "facial warping"],
    "analysis_steps": ["frame extraction", "CNN inference", "temporal verification"]
}
```

**Enhanced Features**:
- **Video**: Frame extraction → Face detection → CNN inference → Temporal verification
- **Audio**: Spectrogram generation → Frequency anomaly detection
- **Text**: LLM pattern detection → Perplexity analysis → Stylistic inconsistency check

---

### 3. **RAG System** (`backend/rag/`)
- **Purpose**: Provide contextual explanations for detected artifacts
- **Components**:
  - `knowledge_base.py`: FAISS vector store initialization
  - `embeddings.py`: Text embedding generation
  - `retriever.py`: Semantic search for explanations

**Knowledge Base Content**:
- Deepfake artifacts (GAN fingerprints, compression artifacts)
- Lip sync mismatch patterns
- Voice cloning artifacts
- Facial warping indicators
- Audio frequency anomalies
- Text generation patterns

**Workflow**:
1. Model detects artifacts → Extract artifact keywords
2. Query FAISS with artifact descriptions
3. Retrieve top-k relevant explanations
4. Generate human-readable explanation

---

### 4. **Memory System** (`backend/memory/`)
- **Purpose**: Store analysis history and context
- **Components**:
  - `memory_store.py`: Vector-based memory storage
  - `metadata.py`: File metadata management

**Stored Data**:
- Uploaded file metadata (type, size, timestamp)
- Prediction history (prediction, confidence, artifacts)
- Analysis steps performed
- Generated reports

**Implementation**:
- Use FAISS for similarity search
- Store metadata in JSON files (can be upgraded to SQLite/PostgreSQL)
- Enable retrieval of similar past analyses

---

### 5. **API Layer** (`backend/api/`)
- **Purpose**: FastAPI endpoints for agent interaction
- **Endpoints**:
  - `POST /upload`: Upload media, return `analysis_id`
  - `POST /analyze`: Trigger agent analysis (with or without upload)
  - `GET /report/{id}`: Retrieve structured report
  - `GET /history`: List past analyses
  - `GET /health`: Health check

**Request/Response Models**:
```python
# POST /analyze
{
    "media_type": "video",  # auto-detected or specified
    "file": <binary>,
    "text": null  # for text analysis
}

# Response
{
    "analysis_id": "uuid",
    "status": "processing" | "completed",
    "report": { ... }  # if completed
}
```

---

### 6. **Frontend Dashboard** (`frontend/src/`)
- **Purpose**: Modern agent-aware UI
- **Components**:
  - `App.js`: Main dashboard layout
  - `components/UploadPanel.js`: Unified media upload
  - `components/AgentTimeline.js`: Real-time reasoning steps
  - `components/ConfidenceGauge.js`: Visual confidence display
  - `components/ArtifactList.js`: Detected artifacts visualization
  - `components/ReportView.js`: Structured report display
  - `components/HistoryPanel.js`: Past analyses list
  - `services/agentApi.js`: API client for agent endpoints

**UI Features**:
- **Dark Theme**: Modern slate/indigo color scheme
- **Progress Animation**: Real-time step-by-step progress
- **Reasoning Timeline**: Visual agent decision flow
- **Confidence Gauges**: Circular progress indicators
- **Artifact Cards**: Expandable artifact details
- **History Sidebar**: Quick access to past analyses

---

## Data Flow

```
User Upload
    ↓
[FastAPI] POST /analyze
    ↓
[Agent Controller] Detect Media Type
    ↓
[Agent Controller] Decompose Task
    ↓
[Agent Controller] Select Tool (image/video/audio/text)
    ↓
[Tool] Execute Detection Model
    ↓
[Tool] Extract Artifacts
    ↓
[RAG] Retrieve Explanations
    ↓
[Memory] Store Analysis
    ↓
[Agent Controller] Generate Report
    ↓
[FastAPI] Return Report
    ↓
[Frontend] Display Results
```

---

## Technology Stack

### Backend
- **FastAPI**: API framework
- **LangGraph**: Agent workflow orchestration
- **FAISS**: Vector similarity search (RAG + Memory)
- **TensorFlow**: Existing model inference
- **OpenCV**: Video/image processing
- **Librosa**: Audio processing
- **Sentence Transformers**: Text embeddings for RAG

### Frontend
- **React 18**: UI framework
- **TailwindCSS**: Styling
- **Recharts** (optional): Chart visualization

---

## File Structure

```
deepfake/
├── backend/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── controller.py          # Main agent orchestrator
│   │   ├── workflow.py            # LangGraph workflow
│   │   └── state.py               # State management
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── detectors.py           # Tool wrappers
│   │   └── base_tool.py           # Base tool class
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── knowledge_base.py      # FAISS initialization
│   │   ├── embeddings.py          # Embedding generation
│   │   └── retriever.py           # Semantic search
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── memory_store.py        # Vector memory
│   │   └── metadata.py            # Metadata management
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py              # Agent API routes
│   ├── predictors/                # Existing (keep)
│   ├── main.py                    # Updated with agent routes
│   └── requirements.txt           # Updated dependencies
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadPanel.js
│   │   │   ├── AgentTimeline.js
│   │   │   ├── ConfidenceGauge.js
│   │   │   ├── ArtifactList.js
│   │   │   ├── ReportView.js
│   │   │   └── HistoryPanel.js
│   │   ├── services/
│   │   │   └── agentApi.js
│   │   ├── App.js                 # Updated dashboard
│   │   └── api.js                 # Updated API client
│   └── package.json
│
├── models/                        # Existing .h5 models
├── data/
│   ├── rag/                       # FAISS index + knowledge base
│   └── memory/                    # Memory storage
└── ARCHITECTURE.md                # This file
```

---

## Implementation Plan

### Phase 1: Backend Foundation
1. ✅ Create directory structure
2. ✅ Implement tool wrappers (enhance existing predictors)
3. ✅ Build RAG knowledge base
4. ✅ Implement memory store
5. ✅ Create agent controller with LangGraph
6. ✅ Add FastAPI agent endpoints

### Phase 2: Frontend Dashboard
1. ✅ Update API client for agent endpoints
2. ✅ Create unified upload panel
3. ✅ Build agent timeline component
4. ✅ Add confidence gauges
5. ✅ Implement artifact visualization
6. ✅ Create report view
7. ✅ Add history panel

### Phase 3: Integration & Testing
1. ✅ End-to-end testing
2. ✅ Error handling
3. ✅ Logging
4. ✅ Performance optimization

---

## Key Design Decisions

1. **LangGraph over CrewAI**: Lighter weight, more control, better for deterministic workflows
2. **FAISS for RAG + Memory**: Fast, efficient, no external database needed initially
3. **Backward Compatibility**: Keep existing `/predict/*` endpoints
4. **Async Processing**: Use FastAPI background tasks for long-running analyses
5. **Modular Tools**: Each detector is a standalone tool, easy to extend

---

## Next Steps

1. Review and approve this architecture
2. Implement backend components
3. Implement frontend components
4. Integration testing
5. Documentation
