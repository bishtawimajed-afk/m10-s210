import httpx

async def call_upstream(name, url, payload, timeout_s=5.0):
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(url, json=payload, timeout=timeout_s)
            resp.raise_for_status()
            return {"name": name, "data": resp.json(), "status": "success"}
        except Exception:
            return {"name": name, "data": None, "status": "failed"}