# DeepGuard AI

DeepGuard AI is a multimodal deepfake detection application built with a FastAPI backend and React frontend. It accepts image, video, audio, and text inputs, executes a modality-specific prediction pipeline, returns a confidence score and report, and stores past analyses for retrieval.

The system combines:

- Modality-specific deepfake prediction pipelines
- An agent-style analysis workflow
- RAG-based artifact explanations using FAISS and Sentence Transformers
- Persistent JSON and FAISS-based analysis memory
- A React dashboard for uploads, reports, confidence, artifacts, and history

## Detection Overview

| Modality | Pipeline | Notebook | Default decision rule |
|---|---|---|---|
| Image | Decode RGB image, resize to `128 x 128`, normalize, CNN inference | `models/image.ipynb` | Score >= 0.5 -> REAL; otherwise FAKE |
| Video | Extract 20 evenly spaced frames, resize and normalize frames, CNN/LSTM inference, average frame scores | `models/Video.ipynb` | Score >= 0.2 -> REAL; otherwise FAKE |
| Audio | Load mono audio at 16 kHz, extract 40 MFCCs, pad or truncate to 130 time steps, Dense network inference | `models/audio.ipynb` | Score >= 0.5 -> REAL; otherwise FAKE |
| Text | Notebook: TF-IDF bi-grams and balanced Logistic Regression. Runtime: tokenization, fixed sequence length, and H5 model inference | `models/text.ipynb` | Score >= 0.5 -> REAL; otherwise FAKE |

## Model and Evaluation Results

The values below come from the training/evaluation outputs recorded in the notebooks. They are dataset-specific and should not be presented as guaranteed performance in production.

| Model | Architecture | Recorded result |
|---|---|---|
| Image | PyTorch CNN with convolution, batch normalization, pooling, dropout, and fully connected layers | Validation accuracy 94.59%, precision 93.44%, recall 95.90%, F1 94.66% at epoch 10 |
| Video | TimeDistributed 2D CNN feature extraction followed by an LSTM and sigmoid output | Held-out Deepfake Dataset-Kaggle test clips: precision 0.89, recall 0.92, F1 0.90 |
| Audio | Dense neural network with 128 and 64-unit ReLU layers, dropout, and sigmoid output | Test classification report: accuracy 1.00; class 0 precision/recall/F1 0.98/1.00/0.99; class 1 precision/recall/F1 1.00/1.00/1.00 |
| Text | TF-IDF bi-gram features with balanced Logistic Regression | Test accuracy 95.30% |

### Video Threshold Trade-off

The video model uses a recall-favoring decision threshold of **0.2** rather than the conventional 0.5 threshold. The held-out clip evaluation reported:

- Precision: **0.89**
- Recall: **0.92**
- F1 score: **0.90**

This lower threshold reduces missed fake clips, while accepting more false positives. The runtime implementation deliberately keeps this threshold fixed inside `video_predictor.py`.

## Repository Structure

```text
Deep-fake-Ai-detection/
├── README.md
├── ARCHITECTURE.md
├── IMPLEMENTATION_SUMMARY.md
├── backend/
│   ├── main.py                 # FastAPI application and legacy prediction routes
│   ├── requirements.txt        # Backend dependencies
│   ├── agents/
│   │   └── controller.py       # Analysis workflow orchestration
│   ├── api/
│   │   └── routes.py           # Agent upload, analyze, report, and history routes
│   ├── predictors/
│   │   ├── model_loader.py     # Loads H5 model artifacts
│   │   ├── image_predictor.py
│   │   ├── video_predictor.py
│   │   ├── audio_predictor.py
│   │   └── text_predictor.py
│   ├── tools/
│   │   └── detectors.py        # Modality tools and artifact extraction
│   ├── rag/
│   │   └── knowledge_base.py   # FAISS/Sentence Transformer explanations
│   └── memory/
│       └── memory_store.py     # Analysis history and metadata
├── frontend/
│   ├── package.json
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── App.js
│       ├── api.js
│       └── components/
├── models/
│   ├── image.ipynb
│   ├── Video.ipynb
│   ├── audio.ipynb
│   └── text.ipynb
└── data/                       # Created at runtime
    ├── rag/
    └── memory/
```

> The repository currently contains model-training notebooks but no exported `*_model.h5` files. Runtime prediction requires the image, video, audio, and text H5 artifacts to be placed in `models/` with the names `image_model.h5`, `video_model.h5`, `audio_model.h5`, and `text_model.h5`.

## How It Works

1. The frontend submits media or text to the FastAPI backend.
2. The agent controller identifies the media type or accepts an explicit type.
3. The controller decomposes the task into modality-specific steps.
4. The selected predictor preprocesses the input and runs the model.
5. The result is interpreted using the configured probability threshold.
6. Artifact indicators are generated and explained through the RAG knowledge base.
7. The report and metadata are stored in the memory component.
8. The frontend displays the prediction, confidence, explanation, timeline, and history.

## Backend Setup

Requirements:

- Python 3.10 or 3.11 is recommended
- TensorFlow and OpenCV dependencies
- A compatible export of each required model

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API documentation is available at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health check: `http://localhost:8000/api/health`

## Frontend Setup

```powershell
cd frontend
npm install
npm start
```

The frontend runs at `http://localhost:3000`.

Set `REACT_APP_API_URL` when the backend is not hosted at `http://localhost:8000`:

```powershell
$env:REACT_APP_API_URL="http://localhost:8000"
npm start
```

## API Reference

### Agent API

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/upload` | Register an uploaded file and receive an analysis ID |
| `POST` | `/api/analyze` | Analyze an image, video, audio, or text payload |
| `GET` | `/api/report/{analysis_id}` | Retrieve a stored analysis report |
| `GET` | `/api/history?limit=20` | Retrieve recent analyses |
| `GET` | `/api/health` | Check backend health |

### Direct Prediction API

| Method | Endpoint | Input |
|---|---|---|
| `POST` | `/predict/image` | Multipart image file |
| `POST` | `/predict/video` | Multipart video file, maximum 200 MB |
| `POST` | `/predict/audio` | Multipart WAV/audio file |
| `POST` | `/predict/text` | JSON body: `{"text":"..."}` |

Example text request:

```powershell
curl.exe -X POST "http://localhost:8000/predict/text" `
  -H "Content-Type: application/json" `
  -d "{\"text\":\"Example text to classify\"}"
```

## Configuration

| Variable | Default | Used by |
|---|---|---|
| `MODELS_DIR` | Repository `models/` directory | Model loader |
| `IMAGE_THRESHOLD` | `0.5` | Image predictions |
| `AUDIO_THRESHOLD` | `0.5` | Audio predictions |
| `TEXT_THRESHOLD` | `0.5` | Text predictions |
| `AUDIO_SR` | `16000` | Audio resampling |
| `AUDIO_N_MFCC` | `40` | MFCC extraction |
| `AUDIO_MAX_LEN` | `130` | Audio time padding/truncation |
| `TEXT_VOCAB_SIZE` | `20000` | Runtime text tokenizer |
| `TEXT_MAX_LEN` | `100` | Runtime text padding |
| `VIDEO_MAX_BYTES` | `209715200` | 200 MB video upload limit |
| `CORS_ORIGINS` | Local React URLs | FastAPI CORS |
| `REACT_APP_API_URL` | `http://localhost:8000` | React API client |

The video threshold is hard-coded to `0.2` in the predictor and is not controlled by an environment variable.

## Implementation Notes

- The image runtime preprocesses each input to `128 x 128 x 3`.
- The video runtime extracts 20 evenly spaced frames and averages the model scores.
- The application implementation currently describes face detection and temporal verification as analysis stages, but the video predictor does not call an external face detector; frame-level CNN/LSTM inference provides the implemented prediction.
- The audio runtime extracts MFCC features, not mel spectrogram images.
- The text runtime uses a generic Keras tokenizer. For notebook-faithful text accuracy, use the saved TF-IDF vectorizer and trained Logistic Regression artifact instead of fitting a new tokenizer on only the input text.
- RAG explanations are generated from an embedded set of modality-specific artifact descriptions.
- Analysis memory is stored in `data/memory/` as JSON metadata plus an FAISS vector index.

## Additional Documentation

- [Architecture](./ARCHITECTURE.md)
- [Implementation Summary](./IMPLEMENTATION_SUMMARY.md)
