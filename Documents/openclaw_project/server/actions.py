import asyncio
import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Any, Awaitable, Callable

from .config import Settings

ACTION_REGISTRY: dict[str, Callable[..., Awaitable[str]]] = {}


def register_action(name: str):
    def decorator(func: Callable[..., Awaitable[str]]):
        ACTION_REGISTRY[name] = func
        return func

    return decorator


@register_action("email")
async def send_email(recipient: str, subject: str, body: str, settings: Settings | None = None) -> str:
    settings = settings or Settings()
    message = EmailMessage()
    message["From"] = settings.smtp_sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    async def _send():
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as client:
            client.starttls()
            client.login(settings.smtp_username, settings.smtp_password)
            client.send_message(message)

    await asyncio.to_thread(_send)
    return f"Email queued to {recipient}."


@register_action("run_script")
async def run_script(script_name: str, settings: Settings | None = None) -> str:
    settings = settings or Settings()
    allowed = set(settings.allowed_scripts)
    if script_name not in allowed:
        return "Script is not whitelisted."

    script = Path(script_name)
    if not script.exists():
        return "Script missing."

    proc = await asyncio.create_subprocess_exec(
        script.resolve(),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        return f"Script failed: {stderr.decode().strip()}"
    return stdout.decode().strip() or "Script completed with no output."


@register_action("status")
async def status(settings: Settings | None = None) -> str:
    return "System appears healthy."
