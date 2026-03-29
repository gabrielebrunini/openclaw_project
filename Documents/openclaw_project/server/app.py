from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from .agent import Agent
from .whatsapp import whatsapp_router
from .config import get_settings

settings = get_settings()
app = FastAPI(title="OpenClaw Personal Server")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = Agent(settings=settings)
app.include_router(whatsapp_router(agent), prefix="/whatsapp", tags=["whatsapp"])


@app.get("/health")
async def health():
    return {"status": "ok", "model": settings.openclaw_model}


@app.post("/agent")
async def chat(request: Request):
    payload = await request.json()
    text = payload.get("text", "")
    if not text:
        return {"error": "text missing"}
    response = await agent.handle_message(text)
    return {"reply": response}
