from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .engine import chat, JarvisError
from .config import settings

app = FastAPI(title='JARVIS AI Multi-Model API', version='0.1.0')

class ChatRequest(BaseModel):
    messages: list[dict] = Field(min_length=1)
    model: str | None = None
    auto: bool = True

@app.get('/health')
async def health():
    return {'status': 'ok', 'api_key_configured': bool(settings.api_key)}

@app.post('/v1/chat')
async def chat_endpoint(body: ChatRequest):
    try:
        return await chat(body.messages, body.model, body.auto)
    except JarvisError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
