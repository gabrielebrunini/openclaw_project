import asyncio
from typing import Any

from .actions import ACTION_REGISTRY
from .config import Settings


class Agent:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def handle_message(self, text: str) -> str:
        text_lower = text.lower().strip()

        if "email" in text_lower:
            action = ACTION_REGISTRY.get("email")
            if action:
                data = {
                    "recipient": self.settings.smtp_sender,
                    "subject": "OpenClaw notice",
                    "body": text,
                    "settings": self.settings,
                }
                return await action(**data)

        if "status" in text_lower:
            return "Server online. WhatsApp bridge ready."

        if "run" in text_lower and "script" in text_lower:
            action = ACTION_REGISTRY.get("run_script")
            if action:
                return await action(script_name="server/scripts/status.sh", settings=self.settings)

        return "Unable to map your request. Update the agent to handle more intents."
