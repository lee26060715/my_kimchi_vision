import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from PIL import Image, UnidentifiedImageError
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = Path(
    os.getenv(
        "AI_MODEL_PATH",
        str(BASE_DIR / "models" / "final_best.pt")
    )
)

MODEL_KEY = os.getenv("AI_MODEL_KEY", "kimchi_yolo_v1")

IMGSZ = int(os.getenv("AI_MODEL_IMGSZ", "1280"))
CONF = float(os.getenv("AI_MODEL_CONF", "0.25"))
DEVICE = 0


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = YOLO(str(MODEL_PATH))
    app.state.model.to("cuda:0")

    print(f"Model loaded: {MODEL_PATH}")

    yield

    del app.state.model

app = FastAPI(
    title="KIMCHI VISION AI Server",
    description="AI 기반 배추 품질 검사 추론 서비스",
    version="0.1.0",
    lifespan=lifespan
)

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "kimchi-vision-ai"
    }

@app.post("/predict/image")
def predict_image(file: UploadFile = File(...)):
    try:
        with Image.open(file.file) as uploaded_image:
            image = uploaded_image.convert("RGB")

    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="유효한 이미지 파일이 아닙니다."
        )

    try:
        model = app.state.model

        results = model.predict(
            source=image,
            imgsz=IMGSZ,
            conf=CONF,
            device=DEVICE,
            save=False,
            verbose=False
        )

        result = results[0]

        detections = []

        for box in result.boxes:
            class_id = int(box.cls.item())

            detections.append({
                "class_id": class_id,
                "class_name": model.names[class_id],
                "confidence": float(box.conf.item()),
                "bbox": box.xyxy[0].tolist()
            })

        return {
            "model_key": MODEL_KEY,
            "inference_ms": result.speed["inference"],
            "detections": detections
        }

    except Exception:
        logging.exception("YOLO inference failed")

        raise HTTPException(
            status_code=500,
            detail="AI 추론 중 오류가 발생했습니다."
        )