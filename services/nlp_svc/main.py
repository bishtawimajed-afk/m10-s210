from fastapi import FastAPI
from contextlib import asynccontextmanager
from pydantic import BaseModel

class ExtractionRequest(BaseModel):
    question: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    yield
    # Shutdown logic

app = FastAPI(title="nlp_svc", lifespan=lifespan)

@app.post("/extract")
async def extract(payload: ExtractionRequest):
    return {"entities": [], "service": "nlp_svc", "question": payload.question}

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}