
import httpx



SERVICES = {

    "nlp_svc": "http://nlp_svc:8000/extract",

    "kg_svc": "http://kg_svc:8000/kg/query",

    "rag_svc": "http://rag_svc:8000/rag/answer"

}



async def call_upstream(client, name, question):

    url = SERVICES.get(name)

    if not url:

        return {"name": name, "data": None, "status": "failed"}

    

    timeout = 10.0 if name == "rag_svc" else 5.0

    try:

        resp = await client.post(url, json={"question": question}, timeout=timeout)

        resp.raise_for_status()

        return {"name": name, "data": resp.json(), "status": "success"}

    except Exception:

        return {"name": name, "data": None, "status": "failed"}

