from fastapi import FastAPI

app = FastAPI(
    title="KIMCHI VISION AI Server",
    description="AI 기반 배추 품질 검사 추론 서비스",
    version="0.1.0"
)

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "kimchi-vision-ai"
    }