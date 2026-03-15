# DeepGuard AI – Autonomous Multimodal Deepfake Detection Agent

This project provides an **Autonomous AI Agent system** built on FastAPI backend and React frontend for intelligent deepfake detection across **image, video, audio, and text** with RAG-powered explanations and memory-based analysis history.

## Project Structure

```
deepfake/
  backend/
    main.py
    predictors/
      __init__.py
      model_loader.py
      image_predictor.py
      video_predictor.py
      audio_predictor.py
      text_predictor.py
    requirements.txt
  frontend/
    package.json
    tailwind.config.js
    postcss.config.js
    src/
      index.css
      index.js
      App.js
      api.js
      components/
        Tabs.js
        ResultBadge.js
        Spinner.js
        ImageTab.js
        VideoTab.js
        AudioTab.js
        TextTab.js
    public/
      index.html
  models/
    image_model.h5
    video_model.h5
    audio_model.h5
    text_model.h5
```

## Backend (FastAPI)

### Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Run

```bash
uvicorn main:app --reload
```

Backend will run at `http://localhost:8000`.

## Frontend (React + TailwindCSS)

### Setup

```bash
cd frontend
npm install
```

### Run

```bash
npm start
```

Frontend will run at `http://localhost:3000`.

## Features

###  Autonomous AI Agent
- **Automatic media type detection** - No need to specify media type
- **Task decomposition** - Breaks down analysis into steps
- **Tool selection** - Automatically selects the right detection tool
- **Cross verification** - Validates results across multiple checks
- **RAG explanations** - Retrieves contextual explanations for detected artifacts
- **Memory system** - Stores and retrieves analysis history

###  Enhanced Detection
- **Video**: Frame extraction → Face detection → CNN inference → Temporal verification
- **Audio**: Spectrogram generation → Frequency anomaly detection
- **Text**: LLM pattern detection → Perplexity analysis → Stylistic inconsistencies
- **Image**: Enhanced artifact detection with GAN fingerprint identification

###  Modern Dashboard
- **Agent reasoning timeline** - See step-by-step analysis progress
- **Confidence gauges** - Visual confidence indicators
- **Artifact visualization** - Expandable artifact cards
- **History panel** - Access past analyses
- **Dark theme** - Modern, professional UI

## API Endpoints

### Agent Endpoints
- `POST /api/upload` - Upload media file
- `POST /api/analyze` - Trigger agent analysis
- `GET /api/report/{id}` - Retrieve analysis report
- `GET /api/history` - Get analysis history
- `GET /api/health` - Health check

### Legacy Endpoints (Backward Compatible)
- `POST /predict/image` - Direct image prediction
- `POST /predict/video` - Direct video prediction
- `POST /predict/audio` - Direct audio prediction
- `POST /predict/text` - Direct text prediction

## Notes

- **Video threshold is fixed to 0.2** (per requirements).
- Other modalities default to threshold **0.5**.
- **Text tokenization / audio feature settings must match training**. This app provides a sensible default pipeline, but if your models were trained with a saved tokenizer/scaler, you should load and use the same artifacts.
- **FAISS and sentence-transformers** are required for RAG and memory features. Install with `pip install -r requirements.txt`.
- Analysis history is stored in `data/memory/` directory (auto-created).

