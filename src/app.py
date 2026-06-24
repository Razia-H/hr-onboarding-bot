"""
app.py
------
FastAPI web interface for the HR Onboarding Assistant.

Endpoints:
  GET  /          → Serves the chat UI (inline HTML)
  POST /chat      → Accepts {message, session_id} → returns {response, session_id, domain}
  GET  /health    → Liveness check
  GET  /history   → Returns conversation history for a session

Run:
  uvicorn app:app --reload --port 8000
"""

import uuid
import logging
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from hr_onboarding import CoordinatorAgent

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

log = logging.getLogger("app")

app = FastAPI(
    title="HR Onboarding Assistant",
    description="Multi-agent AI assistant for new hire onboarding",
    version="2.0.0",
)

# In-memory session store: session_id → CoordinatorAgent instance
_sessions: dict[str, CoordinatorAgent] = {}


def get_session(session_id: str) -> CoordinatorAgent:
    if session_id not in _sessions:
        _sessions[session_id] = CoordinatorAgent()
        log.info(f"New session created: {session_id}")
    return _sessions[session_id]


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None   # client can omit; we'll generate one


class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str


class HistoryResponse(BaseModel):
    session_id: str
    history: list[dict]
    memory: dict


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    return {"status": "ok", "sessions_active": len(_sessions)}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    session_id = req.session_id or str(uuid.uuid4())
    coordinator = get_session(session_id)

    response = coordinator.handle_user_message(req.message)

    return ChatResponse(
        response=response,
        session_id=session_id,
        timestamp=datetime.now().isoformat(),
    )


@app.get("/history", response_model=HistoryResponse)
def history(session_id: str):
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="Session not found.")
    coordinator = _sessions[session_id]
    return HistoryResponse(
        session_id=session_id,
        history=coordinator.history,
        memory=coordinator.memory,
    )


@app.get("/", response_class=HTMLResponse)
def index():
    return HTML_PAGE


# ---------------------------------------------------------------------------
# Inline chat UI
# ---------------------------------------------------------------------------

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>HR Onboarding Assistant</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      background: #0f172a;
      color: #e2e8f0;
      height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
    }
    .container {
      width: 100%;
      max-width: 760px;
      height: 92vh;
      display: flex;
      flex-direction: column;
      background: #1e293b;
      border-radius: 16px;
      box-shadow: 0 25px 60px rgba(0,0,0,0.5);
      overflow: hidden;
    }
    header {
      background: #0f172a;
      padding: 18px 24px;
      border-bottom: 1px solid #334155;
      display: flex;
      align-items: center;
      gap: 12px;
    }
    header .avatar {
      width: 40px; height: 40px;
      background: linear-gradient(135deg, #6366f1, #8b5cf6);
      border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 20px;
    }
    header h1 { font-size: 17px; font-weight: 600; color: #f1f5f9; }
    header p  { font-size: 12px; color: #94a3b8; }

    #messages {
      flex: 1;
      overflow-y: auto;
      padding: 20px 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .msg {
      max-width: 82%;
      padding: 12px 16px;
      border-radius: 14px;
      font-size: 14px;
      line-height: 1.6;
      white-space: pre-wrap;
    }
    .msg.user {
      align-self: flex-end;
      background: #6366f1;
      color: #fff;
      border-bottom-right-radius: 4px;
    }
    .msg.bot {
      align-self: flex-start;
      background: #273449;
      color: #e2e8f0;
      border-bottom-left-radius: 4px;
    }
    .msg.bot .routing-tag {
      font-size: 11px;
      color: #94a3b8;
      margin-bottom: 6px;
      font-style: italic;
    }
    .typing {
      align-self: flex-start;
      background: #273449;
      border-radius: 14px;
      border-bottom-left-radius: 4px;
      padding: 12px 16px;
      display: none;
    }
    .typing span {
      display: inline-block;
      width: 7px; height: 7px;
      background: #94a3b8;
      border-radius: 50%;
      margin: 0 2px;
      animation: bounce 1.2s infinite;
    }
    .typing span:nth-child(2) { animation-delay: 0.2s; }
    .typing span:nth-child(3) { animation-delay: 0.4s; }
    @keyframes bounce {
      0%, 80%, 100% { transform: translateY(0); }
      40%           { transform: translateY(-6px); }
    }

    footer {
      padding: 16px 20px;
      border-top: 1px solid #334155;
      background: #0f172a;
      display: flex;
      gap: 10px;
    }
    #input {
      flex: 1;
      background: #1e293b;
      border: 1px solid #475569;
      border-radius: 10px;
      padding: 12px 16px;
      color: #f1f5f9;
      font-size: 14px;
      outline: none;
      transition: border 0.2s;
    }
    #input:focus { border-color: #6366f1; }
    #send {
      background: #6366f1;
      color: #fff;
      border: none;
      border-radius: 10px;
      padding: 12px 20px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s;
    }
    #send:hover { background: #4f46e5; }
    #send:disabled { background: #334155; cursor: not-allowed; }

    .suggestions {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding: 0 24px 16px;
    }
    .chip {
      background: #1e3a5f;
      border: 1px solid #2d5f8a;
      border-radius: 20px;
      padding: 6px 14px;
      font-size: 12px;
      color: #93c5fd;
      cursor: pointer;
      transition: background 0.15s;
    }
    .chip:hover { background: #1d4ed8; color: #fff; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="avatar">🤖</div>
      <div>
        <h1>HR Onboarding Assistant</h1>
        <p>Powered by multi-agent AI · Ask me anything about your first week</p>
      </div>
    </header>

    <div id="messages">
      <div class="msg bot">
        <div class="routing-tag">System</div>
        Welcome! I'm your HR Onboarding Assistant. I can help you with IT setup, company benefits, team introductions, and scheduling. What would you like to know?
      </div>
    </div>

    <div class="typing" id="typing">
      <span></span><span></span><span></span>
    </div>

    <div class="suggestions" id="suggestions">
      <div class="chip" onclick="sendChip(this)">When will my laptop be ready?</div>
      <div class="chip" onclick="sendChip(this)">How much PTO do I get?</div>
      <div class="chip" onclick="sendChip(this)">When is orientation?</div>
      <div class="chip" onclick="sendChip(this)">How does the 401k match work?</div>
    </div>

    <footer>
      <input id="input" type="text" placeholder="Ask a question about your onboarding…" autocomplete="off"/>
      <button id="send" onclick="sendMessage()">Send</button>
    </footer>
  </div>

  <script>
    let sessionId = null;

    const input   = document.getElementById('input');
    const send    = document.getElementById('send');
    const msgs    = document.getElementById('messages');
    const typing  = document.getElementById('typing');
    const sugBox  = document.getElementById('suggestions');

    input.addEventListener('keydown', e => { if (e.key === 'Enter') sendMessage(); });

    function sendChip(el) {
      input.value = el.textContent;
      sugBox.style.display = 'none';
      sendMessage();
    }

    function addMessage(text, role) {
      const div = document.createElement('div');
      div.className = `msg ${role}`;

      if (role === 'bot') {
        // Strip routing tag from display
        const tagMatch = text.match(/^\[Routed to: ([^\]]+)\]\\n\\n([\s\S]*)/);
        if (tagMatch) {
          const tag = document.createElement('div');
          tag.className = 'routing-tag';
          tag.textContent = '→ ' + tagMatch[1];
          div.appendChild(tag);
          const body = document.createElement('span');
          body.textContent = tagMatch[2];
          div.appendChild(body);
        } else {
          div.textContent = text;
        }
      } else {
        div.textContent = text;
      }

      msgs.appendChild(div);
      msgs.scrollTop = msgs.scrollHeight;
    }

    async function sendMessage() {
      const text = input.value.trim();
      if (!text) return;

      input.value = '';
      send.disabled = true;
      addMessage(text, 'user');

      typing.style.display = 'block';
      msgs.scrollTop = msgs.scrollHeight;

      try {
        const res = await fetch('/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: text, session_id: sessionId }),
        });
        const data = await res.json();
        sessionId = data.session_id;
        typing.style.display = 'none';
        addMessage(data.response, 'bot');
      } catch (err) {
        typing.style.display = 'none';
        addMessage('Sorry, something went wrong. Please try again.', 'bot');
      }

      send.disabled = false;
      input.focus();
    }
  </script>
</body>
</html>
"""
