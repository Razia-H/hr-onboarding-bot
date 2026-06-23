import asyncio
from github_copilot_sdk import CopilotClient

_client = None
_session = None

async def _ensure_session():
    global _client, _session
    if _client is None:
        _client = CopilotClient()
        await _client.start()
    if _session is None:
        _session = await _client.create_session({})
    return _session

async def ask_copilot(prompt: str) -> str:
    session = await _ensure_session()
    response = await session.send({"prompt": prompt})
    return response.get("text", "").strip()
