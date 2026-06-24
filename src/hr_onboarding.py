"""
hr_onboarding.py
----------------
Multi-agent HR onboarding system.

What changed from v1:
- RAG pipeline wired into every specialist agent
- CoordinatorAgent uses LLM-based routing (not keyword matching)
- Conversation history maintained per session
- Short-term memory: employee name stored and reused
- Structured logging via Python logging module
- asyncio.run() removed (ask_copilot is sync)
"""

import logging
import json
from datetime import datetime
from pathlib import Path

from copilot_client import ask_copilot
from rag_pipeline import RAGPipeline

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "onboarding.log"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("hr_onboarding")


# ---------------------------------------------------------------------------
# RAG singleton (built once, shared across agents)
# ---------------------------------------------------------------------------

_rag: RAGPipeline | None = None


def get_rag() -> RAGPipeline:
    global _rag
    if _rag is None:
        log.info("Building RAG index from /data …")
        _rag = RAGPipeline()
        n = _rag.build()
        log.info(f"RAG index ready — {n} chunks indexed.")
    return _rag


# ---------------------------------------------------------------------------
# Specialist agents (all RAG-grounded)
# ---------------------------------------------------------------------------

class ITSetupAgent:
    NAME = "IT Setup"
    SYSTEM_PROMPT = (
        "You are an IT onboarding specialist at a technology company. "
        "Answer questions about laptops, account setup, VPN, email, passwords, "
        "and security requirements. Be clear, concise, and friendly."
    )

    def process(self, message: str, history: list[dict]) -> str:
        log.info(f"[ITSetupAgent] processing: {message!r}")
        answer = get_rag().generate_answer(message, self.SYSTEM_PROMPT)
        log.info(f"[ITSetupAgent] response length: {len(answer)} chars")
        return answer


class PoliciesBenefitsAgent:
    NAME = "Policies & Benefits"
    SYSTEM_PROMPT = (
        "You are an HR policies and benefits specialist. "
        "Answer questions about PTO, holidays, health insurance, retirement plans, "
        "and company policies. Be accurate, clear, and friendly."
    )

    def process(self, message: str, history: list[dict]) -> str:
        log.info(f"[PoliciesBenefitsAgent] processing: {message!r}")
        answer = get_rag().generate_answer(message, self.SYSTEM_PROMPT)
        log.info(f"[PoliciesBenefitsAgent] response length: {len(answer)} chars")
        return answer


class TeamIntroAgent:
    NAME = "Team Introduction"
    SYSTEM_PROMPT = (
        "You are a team onboarding specialist. "
        "Help new hires understand their team structure, meet their manager, "
        "and integrate into the company culture. Be welcoming and informative."
    )

    def process(self, message: str, history: list[dict]) -> str:
        log.info(f"[TeamIntroAgent] processing: {message!r}")
        answer = get_rag().generate_answer(message, self.SYSTEM_PROMPT)
        log.info(f"[TeamIntroAgent] response length: {len(answer)} chars")
        return answer


class SchedulingAgent:
    NAME = "Scheduling"
    SYSTEM_PROMPT = (
        "You are a scheduling and onboarding coordinator. "
        "Help new hires with orientation times, first-week meetings, work hours, "
        "and remote work policies. Give clear and friendly answers."
    )

    def process(self, message: str, history: list[dict]) -> str:
        log.info(f"[SchedulingAgent] processing: {message!r}")
        answer = get_rag().generate_answer(message, self.SYSTEM_PROMPT)
        log.info(f"[SchedulingAgent] response length: {len(answer)} chars")
        return answer


# ---------------------------------------------------------------------------
# Coordinator agent
# ---------------------------------------------------------------------------

DOMAINS = {
    "it": "IT Setup — laptop, accounts, email, VPN, password, security, software",
    "policies": "Policies & Benefits — PTO, leave, holidays, insurance, 401k, stipend, wellness",
    "team": "Team Introduction — manager, team, org chart, buddy, department, colleagues",
    "scheduling": "Scheduling — orientation, first day, meetings, work hours, remote work, calendar",
}

ROUTER_PROMPT = """You are a routing assistant for an HR onboarding system.
Classify the user's question into exactly one of these domains:

{domain_list}

Reply with ONLY the domain key (it, policies, team, or scheduling).
If the question does not fit any domain, reply with: unknown

User question: {question}
Domain:"""


class CoordinatorAgent:
    """
    The only agent that faces the user.
    Responsibilities:
    - Maintain conversation history and employee memory
    - Route questions to specialist agents via LLM classification
    - Format final responses
    - Log all interactions
    """

    def __init__(self) -> None:
        self.specialists = {
            "it": ITSetupAgent(),
            "policies": PoliciesBenefitsAgent(),
            "team": TeamIntroAgent(),
            "scheduling": SchedulingAgent(),
        }
        self.history: list[dict] = []       # full conversation turns
        self.memory: dict = {}              # persistent facts: name, start_date, etc.
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        log.info(f"CoordinatorAgent session started: {self.session_id}")

    # ------------------------------------------------------------------
    # Memory helpers
    # ------------------------------------------------------------------

    def _extract_memory(self, message: str) -> None:
        """Pull employee name from intro messages and store in memory."""
        lower = message.lower()
        for trigger in ("my name is", "i'm ", "i am ", "call me "):
            if trigger in lower:
                idx = lower.index(trigger) + len(trigger)
                name = message[idx:].split()[0].strip(".,!?")
                if name and name not in self.memory.get("name", ""):
                    self.memory["name"] = name.capitalize()
                    log.info(f"[Memory] Stored employee name: {self.memory['name']}")

    def _name_prefix(self) -> str:
        name = self.memory.get("name")
        return f"{name}, " if name else ""

    # ------------------------------------------------------------------
    # Routing (LLM-based)
    # ------------------------------------------------------------------

    def classify(self, message: str) -> str:
        domain_list = "\n".join(
            f'- "{k}": {v}' for k, v in DOMAINS.items()
        )
        prompt = ROUTER_PROMPT.format(
            domain_list=domain_list,
            question=message,
        )
        raw = ask_copilot(prompt).strip().lower().split()[0]
        domain = raw if raw in self.specialists else "unknown"
        log.info(f"[Routing] '{message[:60]}' → domain={domain!r} (raw={raw!r})")
        return domain

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------

    def handle_user_message(self, message: str) -> str:
        self._extract_memory(message)

        # Add user turn to history
        self.history.append({"role": "user", "content": message})

        domain = self.classify(message)
        specialist_answer = self._delegate(domain, message)

        # Format final response
        response = self._format_response(domain, specialist_answer)

        # Add assistant turn to history
        self.history.append({"role": "assistant", "content": response})

        # Log the full exchange as JSON
        self._log_exchange(message, domain, specialist_answer)

        return response

    def _delegate(self, domain: str, message: str) -> str:
        if domain in self.specialists:
            return self.specialists[domain].process(message, self.history)
        return (
            "I'm not sure which team can best help with that. "
            "Please reach out to hr@company.com or support@company.com."
        )

    def _format_response(self, domain: str, answer: str) -> str:
        prefix = self._name_prefix()
        domain_label = DOMAINS.get(domain, "General").split("—")[0].strip()
        routing_note = f"[Routed to: {domain_label}]\n\n" if domain != "unknown" else ""
        return f"{routing_note}{prefix}{answer}"

    def _log_exchange(self, question: str, domain: str, answer: str) -> None:
        entry = {
            "session": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "domain": domain,
            "question": question,
            "answer_preview": answer[:120],
            "memory": self.memory,
            "history_turns": len(self.history),
        }
        log.info(f"[Exchange] {json.dumps(entry)}")


# ---------------------------------------------------------------------------
# CLI runner
# ---------------------------------------------------------------------------

def main():
    print("\n🤖  HR Onboarding Assistant")
    print("=" * 50)
    print("Type 'quit' to exit.\n")

    coordinator = CoordinatorAgent()

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nCoordinator: Thanks for chatting. Welcome aboard! 👋")
            break

        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit", "bye"}:
            name = coordinator.memory.get("name", "")
            print(f"\nCoordinator: Thanks{', ' + name if name else ''}! Welcome aboard! 👋\n")
            break

        response = coordinator.handle_user_message(user_input)
        print(f"\nCoordinator:\n{response}\n{'─' * 50}\n")


if __name__ == "__main__":
    main()