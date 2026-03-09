import json

from src.models.llm import call_ollama
from src.memory.preferences import is_preference_update_query


TOOLS = [
    "plan_simple_trip",
    "get_live_disruptions",
    "update_preferences",
    "general_response",
]


def build_planner_prompt(query: str) -> str:
    return f"""
You are a transit AI planning module.

Your task is to decide which tools must run to answer the user query.

Available tools:

plan_simple_trip
- Used when the user asks how to travel between places.
- Examples: "How do I get from A to B?", "What route goes from A to B?"

get_live_disruptions
- Used when the user asks about delays, disruptions, or service status.

update_preferences
- Used when the user says things like "I prefer buses", "avoid transfers".

general_response
- Used only if none of the tools are required.

IMPORTANT RULES
1. If the query contains BOTH a disruption question AND a travel question, include BOTH tools.
2. Always return JSON only. No explanation.

User query:
{query}

Return format:
{{"plan":["tool_name"]}}
""".strip()


async def generate_plan(query: str) -> list[str]:
    q = query.lower().strip()

    # -------------------------
    # Strong deterministic rules first
    # -------------------------
    if is_preference_update_query(q):
        return ["update_preferences"]

    has_trip = ("from" in q and "to" in q) or ("between" in q and "and" in q)
    disruption_words = ["delay", "delays", "disruption", "disruptions", "late", "status"]
    has_disruption = any(w in q for w in disruption_words)

    if has_trip and has_disruption:
        return ["get_live_disruptions", "plan_simple_trip"]

    if has_trip:
        return ["plan_simple_trip"]

    if has_disruption:
        return ["get_live_disruptions"]

    # -------------------------
    # LLM fallback only for harder/ambiguous cases
    # -------------------------
    prompt = build_planner_prompt(query)
    response = await call_ollama(prompt)

    plan = []

    try:
        data = json.loads(response)
        plan = data.get("plan", [])
    except Exception:
        plan = []

    deduped = []
    for item in plan:
        if item in TOOLS and item not in deduped:
            deduped.append(item)

    if not deduped:
        deduped = ["general_response"]

    return deduped