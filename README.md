[README.md](https://github.com/user-attachments/files/29273822/README.md)
# 🤖 HR Onboarding Assistant

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat&logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.1.20-1C3C3C?style=flat)
![ChromaDB](https://img.shields.io/badge/ChromaDB-0.4.24-F97316?style=flat)
![GitHub Copilot](https://img.shields.io/badge/GitHub_Copilot-Powered-24292F?style=flat&logo=github&logoColor=white)
![Azure](https://img.shields.io/badge/Deployed_on-Azure_Container_Apps-0078D4?style=flat&logo=microsoftazure&logoColor=white)

A **GitHub Copilot-powered multi-agent AI system** that helps new hires navigate their first week at a company. Questions are intelligently routed to specialist agents — all grounded in real company documents via a RAG pipeline.

---

## 🧠 Architecture

```
User (Web UI or CLI)
        │
        ▼
┌─────────────────────────────────┐
│        Coordinator Agent         │
│  • Copilot-powered LLM routing  │
│  • Conversation history         │
│  • Employee memory              │
│  • Structured logging           │
└───────────────┬─────────────────┘
                │ routes to one of
   ┌────────────┼──────────────────────────┐
   ▼            ▼            ▼             ▼
IT Setup    Policies &   Team Intro    Scheduling
Agent       Benefits      Agent         Agent
(Copilot)   (Copilot)    (Copilot)     (Copilot)
   └────────────┴──────────────────────────┘
                │ all agents query
                ▼
     ┌──────────────────────────┐
     │       RAG Pipeline        │
     │  ChromaDB · LangChain     │
     │  SentenceTransformers     │
     └──────────────┬───────────┘
                    │ retrieves from
                    ▼
     ┌──────────────────────────┐
     │  /data/*.txt documents    │
     │  benefits · IT · FAQ      │
     └──────────────────────────┘
```

---

## ✨ Features

| Feature | Details |
|---|---|
| **Multi-agent orchestration** | Central coordinator routes to 4 specialist agents |
| **Copilot-powered routing** | LLM classification — handles synonyms and paraphrases, not just keywords |
| **RAG pipeline** | All agents grounded in real company documents via ChromaDB |
| **Conversation history** | Full turn-by-turn history maintained per session |
| **Employee memory** | Remembers name and context within a session |
| **Structured logging** | JSON logs per exchange written to `/logs/onboarding.log` |
| **Web UI** | FastAPI + inline chat interface, runs at `localhost:8000` |
| **Azure deployment** | Containerized with Docker, deployed to Azure Container Apps |

---

## 📁 Project Structure

```
hr-onboarding-bot/
├── README.md
├── DEMO_SCRIPT.md          ← presentation guide for interviews
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── deploy_azure.ps1        ← one-command Azure deployment (PowerShell)
├── .env.example
│
├── data/
│   ├── benefits.txt
│   ├── it_policies.txt
│   └── onboarding_faq.txt
│
├── logs/
│   └── onboarding.log      ← auto-created on first run
│
└── src/
    ├── app.py              ← FastAPI server + chat UI
    ├── hr_onboarding.py    ← Coordinator + 4 specialist agents
    ├── rag_pipeline.py     ← RAG: load → chunk → embed → retrieve
    └── copilot_client.py   ← GitHub Copilot AI client
```

---

## 🚀 Quick Start

### 1. Clone and install
```bash
git clone https://github.com/Razia-H/hr-onboarding-bot.git
cd hr-onboarding-bot
pip install -r requirements.txt
```

### 2. Add your API key
```bash
cp .env.example .env
# Edit .env and add your key
```

### 3. Run
```bash
# Web UI
cd src
uvicorn app:app --reload --port 8000

# OR CLI
python hr_onboarding.py
```

Open [http://localhost:8000](http://localhost:8000)

---

## 💬 Example Questions

| Question | Routed to |
|---|---|
| "When will my laptop be ready?" | IT Setup |
| "What is my leave balance?" | Policies & Benefits |
| "How does the 401k match work?" | Policies & Benefits |
| "Who is my buddy for the first month?" | Team Introduction |
| "What time is orientation?" | Scheduling |
| "Can I work from home?" | Scheduling |

---

## 🐳 Docker

```bash
# Build and run locally
docker-compose up --build

# Open http://localhost:8000
```

---

## ☁️ Deploy to Azure

```powershell
# Edit ACR_NAME in deploy_azure.ps1 first (must be globally unique)
.\deploy_azure.ps1
```

Deploys to **Azure Container Apps** with:
- API key stored as an Azure secret
- Auto-scaling (1–3 replicas)
- HTTPS endpoint

---

## 🔌 API Reference

### `POST /chat`
```json
{ "message": "How much PTO do I get?", "session_id": "optional-uuid" }
```
```json
{ "response": "Full-time employees receive 15 days...", "session_id": "abc-123", "timestamp": "..." }
```

### `GET /history?session_id=abc-123`
Returns full conversation history and stored memory for a session.

### `GET /health`
Returns server status and active session count.

---

## 🗺️ Roadmap

- [ ] Persistent sessions (Redis)
- [ ] Unit tests for routing + RAG retrieval
- [ ] Azure OpenAI as enterprise model provider
- [ ] Admin dashboard for HR log review
- [ ] Voice mode (Whisper STT)

---

## 👩‍💻 Author

**Razia H** — AI & Automation Engineer
GitHub: [Razia-H](https://github.com/Razia-H)
