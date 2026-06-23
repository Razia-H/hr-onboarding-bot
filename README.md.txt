# HR Onboarding Multi-Agent Assistant

This project is a simple **multi-agent orchestration system** built in Python.  
It simulates an HR onboarding assistant that routes employee questions to the correct specialist agent.

## 🧠 How It Works

### Coordinator Agent
The only agent that interacts with the user.  
It:
- Reads the user's question
- Classifies it into a domain
- Routes it to the correct specialist agent
- Returns a combined answer

### Specialist Agents
Each agent handles one domain:
- **IT Setup Agent** – laptops, accounts, VPN
- **Policies & Benefits Agent** – PTO, holidays, insurance
- **Team Introduction Agent** – manager, team info
- **Scheduling Agent** – orientation, meetings

## ▶️ Running the Project

1. Open a terminal (PowerShell)
2. Navigate to the project folder:


3. Run the assistant:


## 🎯 Purpose

This project is designed for portfolio demonstration:
- Shows understanding of multi-agent orchestration
- Demonstrates routing logic
- Provides a foundation for upgrading to a **Copilot-powered** version
