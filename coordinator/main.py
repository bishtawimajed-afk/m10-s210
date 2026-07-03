import httpx
import asyncio
import logging
import time
from fastapi import FastAPI, HTTPException
from models import AnswerRequest, AnswerResponse
from coordinator.upstream import call_upstream

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Stretch Thu — Multi-Service Coordinator")

SERVICES = {
    "nlp_svc": "http://nlp_svc:8000/extract",
    "kg_svc": "http://kg_svc:8000/kg/query",
    "rag_svc": "http://rag_svc:8000/rag/answer"
}

CLASSIFIER_URL = "http://classifier_svc:8000/classify"

@app.post("/answer", response_model=AnswerResponse)
async def answer(req: AnswerRequest):
    start_time = time.time()
    
    async with httpx.AsyncClient() as client:
        try:
            clf_resp = await client.post(CLASSIFIER_URL, json={"question": req.question}, timeout=5.0)
            clf_resp.raise_for_status()
            routes = clf_resp.json().get("routes", [])
        except Exception:
            raise HTTPException(status_code=500, detail="Failed to contact classifier service")

        tasks = [
            call_upstream(
                name=r["service"],
                url=SERVICES.get(r["service"]),
                payload={"question": req.question},
                timeout_s=(10.0 if r["service"] == "rag_svc" else 5.0)
            )
            for r in routes
        ]
        outcomes = await asyncio.gather(*tasks)

    results = {}
    responded = []
    failed = []

    for outcome in outcomes:
        if outcome["status"] == "success":
            results[outcome["name"]] = outcome["data"]
            responded.append(outcome["name"])
        else:
            failed.append(outcome["name"])

    if not responded and failed:
        raise HTTPException(status_code=503, detail="All upstream services failed")

    latency = time.time() - start_time
    logger.info(
        f"Request: '{req.question}' | Upstreams called: {[r['service'] for r in routes]} | "
        f"Responded: {responded} | Failed: {failed} | Latency: {latency:.2f}s"
    )

    return AnswerResponse(
        results=results,
        partial=len(failed) > 0,
        responded=responded
    )

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}