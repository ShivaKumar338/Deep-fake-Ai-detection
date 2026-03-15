from __future__ import annotations

import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from predictors.audio_predictor import predict_audio
from predictors.image_predictor import predict_image
from predictors.text_predictor import predict_text
from predictors.video_predictor import predict_video

from api.routes import router as agent_router

app = FastAPI(title="DeepGuard AI - Autonomous Multimodal Deepfake Detection Agent")

origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include agent routes
app.include_router(agent_router)


class TextRequest(BaseModel):
    text: str


def _response(prediction: str, confidence: float):
    return {"prediction": prediction, "confidence": float(confidence)}


@app.post("/predict/image")
async def predict_image_endpoint(file: UploadFile = File(...)):
    try:
        data = await file.read()
        pred, conf = predict_image(data, threshold=float(os.getenv("IMAGE_THRESHOLD", "0.5")))
        return _response(pred, conf)
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image prediction failed: {e}")


@app.post("/predict/video")
async def predict_video_endpoint(file: UploadFile = File(...)):
    try:
        data = await file.read()
        max_bytes = int(os.getenv("VIDEO_MAX_BYTES", str(200 * 1024 * 1024)))
        if len(data) > max_bytes:
            raise HTTPException(status_code=413, detail="Video too large. Max 200MB.")
        pred, conf = predict_video(data)  # threshold fixed to 0.2 inside predictor
        return _response(pred, conf)
    except HTTPException:
        raise
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video prediction failed: {e}")


@app.post("/predict/audio")
async def predict_audio_endpoint(file: UploadFile = File(...)):
    try:
        data = await file.read()
        pred, conf = predict_audio(data, threshold=float(os.getenv("AUDIO_THRESHOLD", "0.5")))
        return _response(pred, conf)
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio prediction failed: {e}")


@app.post("/predict/text")
async def predict_text_endpoint(payload: TextRequest):
    try:
        pred, conf = predict_text(payload.text, threshold=float(os.getenv("TEXT_THRESHOLD", "0.5")))
        return _response(pred, conf)
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Text prediction failed: {e}")

