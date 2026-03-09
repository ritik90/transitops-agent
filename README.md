TransitOps Agent

An Agentic AI Transit Copilot built with LangGraph, FastAPI, and Local LLMs

TransitOps Agent is an agentic AI system that helps users plan transit journeys, check service disruptions, and remember travel preferences.

Unlike a simple chatbot, this system uses an AI planning architecture that decides which tools to run to answer a user's question.

The system runs locally with open-source models and is fully containerized using Docker.

What This Project Does

This AI assistant can:

• Plan routes between transit stops
• Check live disruption information
• Remember user travel preferences
• Understand follow-up questions using semantic memory
• Use multiple tools to answer complex questions

Example questions you can ask:

How do I get from Dundrum to Trinity?
Are there delays on the Green Line?
I prefer buses and avoid transfers.
What about tomorrow?

The agent automatically decides which tools to use to answer the question.

Why This Is an Agentic AI System

Traditional chatbots simply respond with text.

TransitOps Agent uses an Agent Architecture:
User Query
     ↓
Planner LLM
     ↓
Tool Executor
     ↓
Tools (Trip Planning, Disruptions, Preferences)
     ↓
Response Builder

The planner decides what actions to take.
Example:

User asks:
Are there delays on the Green Line and how do I get from Dundrum to Trinity?

The planner creates a plan:
["get_live_disruptions", "plan_simple_trip"]

Then the system executes both tools.

Key Features
Multi-Tool AI Agent

The system can run multiple tools to answer a question.

Tools include:

trip planning

disruption checking

preference management

Semantic Memory

The agent remembers past questions using vector embeddings.

Example:
User: How do I get from Dundrum to Trinity?
User: What about tomorrow?

The system recalls the earlier conversation and understands the follow-up.

User Preference Memory

The system stores preferences like:

prefer buses
avoid transfers
prefer direct routes

These preferences influence future route recommendations.

Local-First AI

The project uses open-source models instead of paid APIs.

This means:

• no API costs
• privacy friendly
• runs fully locally

System Architecture

            ┌─────────────────┐
            │   Streamlit UI  │
            └────────┬────────┘
                     │
                     ▼
             ┌──────────────┐
             │   FastAPI    │
             │     API      │
             └──────┬───────┘
                    │
                    ▼
            ┌───────────────┐
            │ LangGraph     │
            │ Agent Graph   │
            └──────┬────────┘
                   │
      ┌────────────┼────────────┐
      ▼            ▼            ▼
Planner LLM   Tool Executor   Memory
                   │
     ┌─────────────┼─────────────┐
     ▼             ▼             ▼
Trip Planner   Disruption Tool   Preferences

Tech Stack
Backend

Python

FastAPI

LangGraph

SQLite

AI

Ollama (local LLM)

Sentence Transformers

Semantic embeddings

Frontend

Streamlit

Infrastructure

Docker

Docker Compose

Project Structure

transitops-agent
│
├── apps
│   ├── api
│   │   ├── main.py
│   │   └── routers
│   │
│   └── ui
│       └── app.py
│
├── src
│   ├── agents
│   ├── graph
│   ├── memory
│   ├── services
│   └── storage
│
├── docker
│   ├── Dockerfile.api
│   ├── Dockerfile.ui
│   └── docker-compose.yml
│
├── pyproject.toml
└── README.md

Running the Project
Option 1 — Run with Docker (Recommended)

Start the system:
docker compose -f docker/docker-compose.yml up --build

Then open:
http://localhost:8501

This launches the Streamlit UI.

Option 2 — Run Locally

Start the API:
make run-api

Start the UI:
streamlit run apps/ui/app.py

Example Queries

Try these in the chat UI:
How do I get from Dundrum to Trinity?
I prefer buses and avoid transfers
What about tomorrow?
Are there delays on the Green Line?

Future Improvements

Possible enhancements:

• Real GTFS transit feeds
• Interactive transit map
• Advanced route optimization
• Agent evaluation framework
• Multi-agent collaboration

Learning Goals of This Project

This project was built to learn:

• Agentic AI system design
• LLM planning architectures
• Tool-based AI workflows
• semantic memory systems
• production-ready AI infrastructure

Author

Ritik Saxena
MSc Computer Science – Data Science
Trinity College Dublin

If you found this project interesting
Consider starring the repository.
