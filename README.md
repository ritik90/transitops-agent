# 🚌 TransitOps Agent

> An Agentic AI Transit Copilot built with LangGraph, FastAPI, and Local LLMs.

TransitOps Agent is an agentic AI system that helps users plan transit journeys, check service disruptions, and remember travel preferences — all running **fully locally** with open-source models and Docker.

---

## 🧠 What Makes It Agentic?

Traditional chatbots simply respond with text. TransitOps Agent uses an **LLM planning architecture** that decides *which tools to run* in order to answer a question.

```
User Query
    ↓
Planner LLM        ← decides what to do
    ↓
Tool Executor      ← runs the right tools
    ↓
Tools: Trip Planner · Disruptions · Preferences
    ↓
Response Builder
```

**Example:**

> *"Are there delays on the Green Line and how do I get from Dundrum to Trinity?"*

The planner creates a plan: `["get_live_disruptions", "plan_simple_trip"]` and executes both tools in parallel before building a unified response.

---

## ✨ Features

- **Multi-tool AI Agent** — runs multiple tools in a single query (trip planning, disruptions, preferences)
- **Semantic Memory** — remembers past questions using vector embeddings, enabling natural follow-up questions
- **User Preference Memory** — stores preferences like "prefer buses" or "avoid transfers" and applies them to future recommendations
- **Local-First AI** — powered by Ollama and open-source models; no API keys, no costs, fully private
- **Fully Containerised** — one `docker compose` command to run everything

---

## 💬 Example Queries

Try these in the chat UI:

```
How do I get from Dundrum to Trinity?
Are there delays on the Green Line?
I prefer buses and avoid transfers.
What about tomorrow?
```

The agent understands follow-ups — it recalls the earlier conversation context automatically.

---

## 🏗️ Architecture

```
┌─────────────────┐
│   Streamlit UI  │
└────────┬────────┘
         │
         ▼
  ┌──────────────┐
  │   FastAPI    │
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐
  │  LangGraph   │
  │  Agent Graph │
  └──────┬───────┘
         │
 ┌───────┼───────┐
 ▼       ▼       ▼
Planner  Tools  Memory
         │
 ┌───────┼──────────┐
 ▼       ▼          ▼
Trip  Disruptions  Preferences
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, LangGraph |
| AI / LLM | Ollama (local LLM), Sentence Transformers |
| Memory | Semantic embeddings, SQLite |
| Frontend | Streamlit |
| Infrastructure | Docker, Docker Compose |

---

## 🚀 Getting Started

### Prerequisites

- [Docker](https://www.docker.com/) & Docker Compose
- [Ollama](https://ollama.com/) installed locally (for local LLM)

### 1. Clone the repository

```bash
git clone https://github.com/ritik90/transitops-agent.git
cd transitops-agent
```

### 2. Set up environment variables

```bash
cp .env.example .env
# Edit .env with your configuration
```

### Option A — Run with Docker (Recommended)

```bash
docker compose -f docker/docker-compose.yml up --build
```

Then open **[http://localhost:8501](http://localhost:8501)** in your browser.

### Option B — Run Locally

```bash
# Start the API
make run-api

# In a separate terminal, start the UI
streamlit run apps/ui/app.py
```

---

## 📁 Project Structure

```
transitops-agent/
├── apps/
│   ├── api/
│   │   ├── main.py
│   │   └── routers/
│   └── ui/
│       └── app.py
├── src/
│   ├── agents/
│   ├── graph/
│   ├── memory/
│   ├── services/
│   └── storage/
├── data/
│   └── raw/mock_transit/
├── docker/
│   ├── Dockerfile.api
│   ├── Dockerfile.ui
│   └── docker-compose.yml
├── .env.example
├── Makefile
├── pyproject.toml
└── README.md
```

---

## 🔮 Roadmap

- [ ] Real GTFS transit feed integration
- [ ] Interactive transit map
- [ ] Advanced route optimisation
- [ ] Agent evaluation framework
- [ ] Multi-agent collaboration

---

## 🎓 Learning Goals

This project was built to explore:

- Agentic AI system design
- LLM planning architectures
- Tool-based AI workflows
- Semantic memory systems
- Production-ready AI infrastructure with Docker

---

## 👤 Author

**Ritik Saxena**
MSc Computer Science — Data Science
Trinity College Dublin

If you found this project interesting, consider ⭐ starring the repository!
