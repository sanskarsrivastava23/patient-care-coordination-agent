# 🏥 Patient Care Coordinator (Multi-Agent LangGraph + RAG)

[![Tests](https://img.shields.io/badge/pytest-30%2F30%20passed-brightgreen)](tests/)
[![Framework](https://img.shields.io/badge/LangGraph-Multi--Agent-blue)](graph/workflow.py)
[![UI](https://img.shields.io/badge/Streamlit-Live%20Demo-ff4b4b)](streamlit_app.py)

An event-driven, multi-agent **LangGraph** and **RAG** care-coordination assistant that routes patient queries across specialist agents, retrieves structured care records alongside ChromaDB document context, flags sensitive clinical requests for human review, and synthesizes a query-aware response.

**[🚀 Live Demo](<your-streamlit-url>)** • **[💻 GitHub Repository](<your-github-repo-url>)**

---

## Architecture

```text
                        ┌──────────────────────┐
                        │   Streamlit UI / CLI │
                        │  (streamlit_app.py)  │
                        └──────────┬───────────┘
                                   │
                                   ▼
                        ┌──────────────────────┐
                        │   Supervisor Agent   │
                        │  (Structured Output  │
                        │  SupervisorDecision) │
                        └──────────┬───────────┘
           ┌───────────────────────┼───────────────────────┐
           ▼                       ▼                       ▼
┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────────┐
│    Patient Agent    │ │   Clinical Agent    │ │  Care Management Agent  │
│ • Profile, history, │ │ • Lab status checks │ │ • Appointments,         │
│   allergies, visits │ │ • Current meds &    │ │   referrals, follow-ups │
│ • ChromaDB RAG over │ │   interaction rules │ │ • Deterministic routing │
│   patient_docs/     │ │ • ChromaDB RAG over │ │   + sensitive action    │
│                     │ │   clinical_docs/    │ │   human-review flag     │
└──────────┬──────────┘ └──────────┬──────────┘ └────────────┬────────────┘
           └───────────────────────┼───────────────────────┘
                                   │
                                   ▼
                        ┌──────────────────────┐
                        │   Care Coordinator   │
                        │ • Timeline, pending  │
                        │   actions, conflicts │
                        │ • Guardrailed final  │
                        │   patient response   │
                        └──────────────────────┘
```
## Key Feature & Engineering Highlights

Structured Supervisor Routing: Uses SupervisorDecision (Pydantic) to decompose user requests into AgentTask items, set needs_clarification when needed, and route across specialist agents.

Parallel Specialist Fan-Out (StateGraph): Executes patient_agent, clinical_agent, and care_management_agent branches over PatientCareState before consolidating in care_coordinator.

Dual RAG + Deterministic Tools: Combines JSON-backed care, lab, and medication tools with ChromaDB vector retrieval (FastEmbedEmbeddings with BAAI/bge-small-en-v1.5) over data/patient_docs/ and data/clinical_docs/.

Provider-Neutral llm_factory: Switches seamlessly between local Ollama (llama3.2) and cloud providers (Gemini / Groq) via environment variables without changing agent logic.

Safety & Non-Diagnostic Guardrails: Flags medication/treatment/diagnostic change requests and cross-patient record mismatches for human/clinician review while avoiding autonomous clinical recommendations.

Interactive Demo & Traceability: Includes sample patient profiles (P1001–P1003), one-click test prompts, and a collapsible LangGraph Execution Trace panel in Streamlit.

## Project Structure
```text
patient-care-coordination-agent/
├── agents/
│   ├── supervisor.py            # Intent classification & task routing
│   ├── patient_agent.py         # Patient records + patient_docs Chroma RAG
│   ├── clinical_agent.py        # Labs, medications + clinical_docs Chroma RAG
│   ├── care_management_agent.py # Deterministic appointment/referral/followup tools
│   └── care_coordinator.py      # Timeline, conflict checks & final response synthesis
├── graph/
│   ├── state.py                 # PatientCareState TypedDict schema
│   ├── schemas.py               # AgentTask & SupervisorDecision Pydantic models
│   └── workflow.py              # LangGraph StateGraph definition & compilation
├── tools/
│   ├── patient_tools.py         # Profile, history, visits & timeline helpers
│   ├── lab_tools.py             # Lab retrieval & reference-range status checks
│   ├── medication_tools.py      # Current medications & known interaction checks
│   └── care_tools.py            # Appointments, referrals & overdue follow-ups
├── data/                        # Synthetic patient records & .txt clinical/patient docs
├── tests/                       # Pytest unit & graph integration test suite (30/30)
├── app.py                       # CLI entry point
├── streamlit_app.py             # Streamlit web UI with execution trace
└── requirements.txt
```

**Quick Start**
```
1. Clone & Install Dependencies
Bash
git clone <your-github-repo-url>
cd patient-care-coordination-agent
python -m venv .venv

Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
2. Configure Environment Variables
Create a .env file in the project root (see .env.example):
```

# Code snippet
**Cloud mode (recommended for deployment)**
```
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
GOOGLE_API_KEY=your_google_ai_studio_key

Optional: Groq cloud inference
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=your_groq_api_key

Optional: Local Ollama mode
LLM_PROVIDER=ollama
LLM_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434

3. Run the App & Test Suite
Bash

Launch Streamlit web app
streamlit run streamlit_app.py

Or run the interactive CLI
python app.py

**Run unit & integration tests**
pytest -v
```

# Synthetic Data Disclaimer
All patient profiles, lab values, medications, appointments, referrals, follow-ups, and clinical/patient notes in data/ are synthetic fixtures created solely for demonstration and testing purposes. The system does not provide medical diagnosis, prescribing, or clinical treatment decisions.
