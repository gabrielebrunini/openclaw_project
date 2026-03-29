# OpenClaw Personal Server

This repository stages a minimal OpenClaw server you can run on the Mac mini. The server exposes a FastAPI agent endpoint, a WhatsApp webhook bridge, and a simple intent router to trigger local automations such as sending mail or shell commands. It is intentionally minimal so you can extend it with production-grade security, logging, and credential storage before giving the agent broader permissions.

## Setup
1. Install Python 3.11 (or later) and use a `venv` inside this repo (`python -m venv .venv`, `source .venv/bin/activate`).
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `server/.env.example` to `server/.env` and fill in your secrets (OpenAI key, Gmail SMTP credentials, Twilio WhatsApp sandbox information).
4. Run migrations/scripts you add later before launching the server.

## Running the agent
```
source .venv/bin/activate
uvicorn server.app:app --host 0.0.0.0 --port 8000 --reload
```
For production, wrap the command with a launchd/launchctl job so the server restarts after reboots.

## Architecture
- `server/app.py` boots the FastAPI app, mounts the agent router, and wires the WhatsApp webhook.
- `server/agent.py` receives messages, normalizes intents, and forwards them to a local action registry.
- `server/actions.py` holds low-level helpers (e.g., `send_email`, `execute_command`) that call local APIs or shell scripts. Each helper enforces a whitelist of allowed operations.
- `server/whatsapp.py` translates inbound WhatsApp text into agent calls and formats outbound replies via Twilio.
- `server/config.py` centralizes environment variables and secrets.

## WhatsApp integration
1. Provision a Twilio WhatsApp sandbox or Business endpoint.
2. Point Twilio messaging webhooks to `https://<public-url>/whatsapp/inbound` (use `ngrok` locally during development).
3. Configure `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_FROM`, `WHATSAPP_ALLOWED_NUMBER`, and `AGENT_ENDPOINT_HOST` (public HTTPS URL for outbound replies).
4. Deploy the server, then test by messaging the WhatsApp sandbox number.

## Next steps
- Add OpenAI/Claude/OpenClaw request handlers inside `server/agent.py`.
- Harden credential storage by using `pass` or the macOS Keychain; avoid hardcoding secrets.
- Wire the agent to system-level automations (calendar, email, filesystem) via carefully reviewed scripts.
- Configure macOS firewall (pfctl) to expose only necessary ports and restrict inbound SSH.
