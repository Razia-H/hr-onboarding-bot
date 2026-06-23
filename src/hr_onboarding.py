import asyncio
from copilot_client import ask_copilot

class ITSetupAgent:
    SYSTEM_PROMPT = (
        "You are an IT onboarding specialist. "
        "Answer questions about laptops, accounts, VPN, and access. "
        "Be clear, friendly, and helpful."
    )

    def process(self, message: str) -> str:
        prompt = f"{self.SYSTEM_PROMPT}\n\nNew hire question: {message}"
        return asyncio.run(ask_copilot(prompt))


import asyncio
from copilot_client import ask_copilot

class PoliciesBenefitsAgent:
    SYSTEM_PROMPT = (
        "You are an HR policies and benefits specialist. "
        "Answer questions about PTO, holidays, insurance, and company policies. "
        "Be clear, accurate, and friendly."
    )

    def process(self, message: str) -> str:
        prompt = f"{self.SYSTEM_PROMPT}\n\nNew hire question: {message}"
        return asyncio.run(ask_copilot(prompt))


import asyncio
from copilot_client import ask_copilot

class TeamIntroAgent:
    SYSTEM_PROMPT = (
        "You are a team onboarding specialist. "
        "You introduce new hires to their team, manager, and department. "
        "Provide friendly, welcoming, and helpful answers."
    )

    def process(self, message: str) -> str:
        prompt = f"{self.SYSTEM_PROMPT}\n\nNew hire question: {message}"
        return asyncio.run(ask_copilot(prompt))


import asyncio
from copilot_client import ask_copilot

class SchedulingAgent:
    SYSTEM_PROMPT = (
        "You are a scheduling and onboarding coordinator. "
        "You help new hires with orientation times, meetings, and calendar-related questions. "
        "Give clear, friendly, and helpful answers."
    )

    def process(self, message: str) -> str:
        prompt = f"{self.SYSTEM_PROMPT}\n\nNew hire question: {message}"
        return asyncio.run(ask_copilot(prompt))


class CoordinatorAgent:
    """
    HR Onboarding Coordinator

    - Only agent that talks to the user.
    - Routes questions to specialist child agents.
    """

    def __init__(self) -> None:
        self.it_agent = ITSetupAgent()
        self.policies_agent = PoliciesBenefitsAgent()
        self.team_agent = TeamIntroAgent()
        self.scheduling_agent = SchedulingAgent()

    def handle_user_message(self, message: str) -> str:
        domain = self.classify(message)
        specialist_response = self.delegate_to_specialist(domain, message)
        return self.format_response(message, domain, specialist_response)

    def classify(self, message: str) -> str:
        text = message.lower()

        if any(k in text for k in ["laptop", "vpn", "email", "account", "password"]):
            return "it"
        if any(k in text for k in ["pto", "benefits", "insurance", "policy", "holiday"]):
            return "policies"
        if any(k in text for k in ["team", "manager", "org chart", "who will i work with"]):
            return "team"
        if any(k in text for k in ["schedule", "orientation", "meeting", "calendar"]):
            return "scheduling"

        return "unknown"

    def delegate_to_specialist(self, domain: str, message: str) -> str:
        if domain == "it":
            return self.it_agent.process(message)
        if domain == "policies":
            return self.policies_agent.process(message)
        if domain == "team":
            return self.team_agent.process(message)
        if domain == "scheduling":
            return self.scheduling_agent.process(message)
        return (
            "I’m not sure which area this falls into, so I would connect you with HR "
            "for a custom answer."
        )

    def format_response(self, original_message: str, domain: str, specialist_answer: str) -> str:
        header = "Welcome to the company! I’m your HR Onboarding Coordinator.\n"
        routing_info = f"(Internally routed to: {domain.upper()} specialist)\n" if domain != "unknown" else ""
        return (
            f"{header}{routing_info}\n"
            f"Your question:\n- {original_message}\n\n"
            f"Answer:\n{specialist_answer}\n"
        )


def main():
    coordinator = CoordinatorAgent()
    print("HR Onboarding Assistant (multi-agent demo)")
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ")
        if user_input.strip().lower() in {"quit", "exit"}:
            print("Coordinator: Thanks for chatting. Welcome aboard!")
            break

        response = coordinator.handle_user_message(user_input)
        print("\nCoordinator:\n" + response + "\n" + "-" * 60 + "\n")


if __name__ == "__main__":
    main()
