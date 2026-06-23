# 🤖 Copilot‑Powered Multi‑Agent HR Onboarding Assistant

This project is a **Copilot‑powered multi‑agent orchestration system** built in Python.  
It simulates an HR onboarding assistant that intelligently routes new‑hire questions to the correct specialist agent — each one backed by **GitHub Copilot** for AI‑generated responses.

This project demonstrates:
- Multi‑agent architecture  
- Domain classification & routing  
- AI‑powered specialist agents  
- Clean orchestration logic  
- Real‑world HR onboarding simulation  

---

## 🧠 System Architecture

```
┌──────────────────────────────┐
│      Coordinator Agent        │
│  - Only agent that talks      │
│    to the user                │
│  - Classifies question        │
│  - Routes to specialist       │
└───────────────┬──────────────┘
                │
 ┌──────────────┼───────────────────────────────────────────┐
 │              │                   │                        │
 ▼              ▼                   ▼                        ▼
IT Setup     Policies &         Team Intro              Scheduling
Agent        Benefits Agent     Agent                   Agent
(Copilot)    (Copilot)          (Copilot)               (Copilot)
```

Each specialist agent uses the **GitHub Copilot SDK** to generate domain‑specific answers.

---

## 🚀 Features

### ✔ Multi‑Agent Orchestration  
A central coordinator routes questions to the correct domain expert.

### ✔ 4 Copilot‑Powered Specialist Agents  
- **IT Setup Agent**  
- **Policies & Benefits Agent**  
- **Team Introduction Agent**  
- **Scheduling Agent**

Each agent has its own system prompt and uses Copilot to generate responses.

### ✔ Realistic HR Onboarding Simulation  
The assistant behaves like a real HR coordinator welcoming a new employee.

---

## 📁 Project Structure

```
hr-onboarding-bot/
│
├── README.md
├── requirements.txt
└── src/
    ├── hr_onboarding.py
    └── copilot_client.py
```

---

## ▶️ Running the Project

### 1. Install dependencies

```
pip install -r requirements.txt
```

### 2. Run the assistant

```
python src/hr_onboarding.py
```

### 3. Ask questions like:

- “When will my laptop be ready”
- “How much PTO do I get”
- “Who is my manager”
- “When is orientation”

The coordinator will route your question to the correct Copilot‑powered agent.

---

## 🧩 How It Works

### **1. User asks a question**  
Example: “How much PTO do I get?”

### **2. Coordinator Agent classifies the domain**  
Keywords → “PTO”, “benefits” → Policies & Benefits Agent

### **3. Coordinator routes the question**  
It calls the correct specialist agent.

### **4. Specialist agent uses Copilot**  
Each agent sends a prompt to GitHub Copilot with:
- A domain‑specific system prompt  
- The user’s question  

### **5. Copilot generates the answer**  
The coordinator formats it and returns it to the user.

---

## 🔮 Future Enhancements

These are great additions for future versions:

- Add a **web interface** (Flask or Streamlit)
- Add **memory** so the assistant remembers employee details
- Add **logging** for agent interactions
- Add **unit tests** for classification logic
- Add **vector search** for company documents
- Add **voice mode** using speech‑to‑text

---

## 🎯 Purpose of This Project

This project was built to demonstrate:

- Understanding of multi‑agent orchestration  
- Ability to integrate GitHub Copilot programmatically  
- Clean architecture and modular design  
- Real‑world HR onboarding workflow simulation  
- Portfolio‑ready AI engineering skills  

---

## 👩‍💻 Author

**Razia H**  
AI & Automation Enthusiast  
GitHub: https://github.com/Razia-H

