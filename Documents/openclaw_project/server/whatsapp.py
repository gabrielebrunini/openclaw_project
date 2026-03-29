from fastapi import APIRouter, Form, Response
from fastapi.responses import PlainTextResponse

from .agent import Agent


def whatsapp_router(agent: Agent) -> APIRouter:
    settings = agent.settings
    router = APIRouter()

    @router.post("/inbound")
    async def inbound_webhook(Body: str = Form(...), From: str = Form(...)) -> Response:
        if From != settings.whatsapp_allowed_number:
            return PlainTextResponse("", status_code=204)
        reply = await agent.handle_message(Body)
        xml = f"""<Response><Message>{reply}</Message></Response>"""
        return PlainTextResponse(content=xml, media_type="application/xml")

    return router
