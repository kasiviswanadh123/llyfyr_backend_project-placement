from fastapi import FastAPI, Request, HTTPException
import hmac
import hashlib
import os

from app.database import init_db, insert_message, list_messages, stats
from app.models import WebhookMessage

app = FastAPI()

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
        <head>
            <title>Lyftr Project API</title>
        </head>
        <body style="font-family: sans-serif; text-align:center; margin-top:50px;">
            <h1>Lyftr Project API</h1>
            <p>Use <a href="/docs">/docs</a> to explore the API</p>
            <p>Health check: <a href="/health/live">/health/live</a></p>
        </body>
    </html>
    """


@app.on_event("startup")
def startup():
    if not WEBHOOK_SECRET:
        raise RuntimeError("WEBHOOK_SECRET not set")
    init_db()

@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    if not WEBHOOK_SECRET:
        raise HTTPException(status_code=503)
    return {"status": "ready"}

@app.post("/webhook")
async def webhook(request: Request):
    raw = await request.body()
    sig = request.headers.get("X-Signature")

    expected = hmac.new(
        WEBHOOK_SECRET.encode(),
        raw,
        hashlib.sha256
    ).hexdigest()

    if sig != expected:
        raise HTTPException(status_code=401, detail="invalid signature")

    data = await request.json()
    msg = WebhookMessage(**data)

    result = insert_message({
        "message_id": msg.message_id,
        "from": msg.from_,
        "to": msg.to,
        "ts": msg.ts,
        "text": msg.text
    })

    return {"status": "ok", "result": result}

@app.get("/messages")
def messages(
    limit: int = 50,
    offset: int = 0,
    from_: str = None,
    since: str = None,
    q: str = None
):
    data, total = list_messages(limit, offset, from_, since, q)
    return {
        "data": data,
        "total": total,
        "limit": limit,
        "offset": offset
    }

@app.get("/stats")
def stats_api():
    return stats()
