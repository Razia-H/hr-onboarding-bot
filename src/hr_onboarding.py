class ITSetupAgent:
    def process(self, message: str) -> str:
        return (
            "IT Setup:\n"
            "- Your laptop will be ready on Day 1.\n"
            "- Email and other accounts are created 24 hours before your start date.\n"
            "- VPN instructions will be sent to your personal email before you start."
        )


class PoliciesBenefitsAgent:
    def process(self, message: str) -> str:
        return (
            "Policies & Benefits:\n"
            "- Full-time employees receive 15 days of PTO per year.\n"
            "- We observe 10 company holidays.\n"
            "- Medical, dental, and vision coverage begin on your start date."
        )


class TeamIntroAgent:
    def process(self, message: str) -> str:
        return (
            "Team Introduction:\n"
            "- You’ll join the Data Insights team.\n"
            "- Your manager is Alex Rivera.\n"
            "- The team focuses on analytics and reporting for internal stakeholders."
        )


class SchedulingAgent:
    def process(self, message: str) -> str:
        return (
            "Scheduling:\n"
            "- New hire orientation is held every Monday at 9:00 AM.\n"
            "- Your 1:1 with your manager will be scheduled in your first week.\n"
            "- You can request extra meetings via the internal calendar system."
        )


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
