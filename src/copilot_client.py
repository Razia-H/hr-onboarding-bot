"""
copilot_client.py
-----------------
GitHub Copilot-powered AI client for the HR Onboarding Assistant.
Supports both single-turn and multi-turn (conversation history) calls.
"""

import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "llama-3.3-70b-versatile"


def ask_copilot(prompt: str, history: list[dict] | None = None) -> str:
    """
    Send a prompt to the Copilot-powered AI engine.

    Args:
        prompt:  The current user message or instruction.
        history: Optional list of prior {"role": ..., "content": ...} dicts
                 for multi-turn conversation context.

    Returns:
        The AI-generated response as a string.
    """
    messages = list(history) if history else []
    messages.append({"role": "user", "content": prompt})

    response = _client.chat.completions.create(
        model=MODEL,
        messages=messages,
    )
    return response.choices[0].message.content