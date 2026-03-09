from src.graph.state import AgentState
from src.graph.utils import append_trace
from src.memory.preferences import extract_preferences_from_query, is_preference_update_query
from src.memory.session_memory import get_session_profile, update_session_profile
from src.models.grounded_formatter import format_trip_result_grounded
from src.models.llm import call_ollama, looks_unsafe_for_trip_response
from src.models.prompts import build_trip_explanation_prompt
from src.ranking.route_ranker import rank_trip_result
from src.tools.live_transit import get_live_disruptions
from src.tools.trip_planner import plan_simple_trip_tool
from src.memory.preferences import (
    extract_preferences_from_query,
    is_preference_update_query,
    is_preference_reset_query,
)
from src.memory.session_memory import (
    get_session_profile,
    update_session_profile,
    reset_session_profile,
)
from src.agents.planner import generate_plan
from src.memory.vector_recall import recall_similar_messages


async def planner_llm(state: AgentState) -> AgentState:
    query = state["user_query"]
    session_id = state.get("session_id", "default")

    profile = get_session_profile(session_id)
    recalled_messages = recall_similar_messages(session_id, query)

    query_lower = query.lower().strip()

    is_explicit_trip = ("from" in query_lower and "to" in query_lower) or (
        "between" in query_lower and "and" in query_lower
    )
    is_explicit_preference = is_preference_update_query(query_lower)
    is_explicit_disruption = any(
        word in query_lower
        for word in ["delay", "delays", "disruption", "disruptions", "late", "status"]
    )

    contextual_query = query

    if recalled_messages:
        best_memory = recalled_messages[0]
        best_memory_clean = best_memory.rstrip("?.! ")

        if not is_explicit_trip and not is_explicit_preference:
            # vague time follow-up
            if query_lower.startswith("what about tomorrow morning"):
                contextual_query = f"{best_memory_clean} tomorrow morning"
            elif query_lower.startswith("what about tomorrow evening"):
                contextual_query = f"{best_memory_clean} tomorrow evening"
            elif query_lower.startswith("what about tomorrow"):
                contextual_query = f"{best_memory_clean} tomorrow"
            elif query_lower.startswith("what about today"):
                contextual_query = f"{best_memory_clean} today"
            elif query_lower.startswith("what about morning"):
                contextual_query = f"{best_memory_clean} morning"
            elif query_lower.startswith("what about evening"):
                contextual_query = f"{best_memory_clean} evening"
            elif query_lower.startswith("what about"):
                contextual_query = best_memory_clean
            else:
                contextual_query = query
        else:
            contextual_query = query

    plan = await generate_plan(contextual_query)

    return {
        **state,
        "task_type": plan[0],
        "plan": plan,
        "resolved_query": contextual_query,
        "user_profile": profile,
        "trace": append_trace(state, "planner_llm"),
        "debug": {
            **state.get("debug", {}),
            "planner_output": plan,
            "memory_recall": recalled_messages,
            "contextual_query": contextual_query,
        },
    }

async def tool_executor(state: AgentState) -> AgentState:

    plan = state.get("plan", [])
    query = state.get("resolved_query", state.get("user_query", ""))
    session_id = state.get("session_id", "default")
    user_profile = state.get("user_profile", {})

    traced_state: AgentState = {
        **state,
        "trace": append_trace(state, "tool_executor"),
    }

    # -------------------------
    # Preference updates
    # -------------------------
    if "update_preferences" in plan:

        if is_preference_reset_query(query):
            updated_profile = reset_session_profile(session_id)

            traced_state["user_profile"] = updated_profile
            traced_state["debug"] = {
                **traced_state.get("debug", {}),
                "preference_reset": True,
            }

        else:
            updates = extract_preferences_from_query(query)
            updated_profile = update_session_profile(session_id, updates)

            traced_state["user_profile"] = updated_profile
            traced_state["debug"] = {
                **traced_state.get("debug", {}),
                "preference_updates": updates,
            }

    # -------------------------
    # Disruption tool
    # -------------------------
    if "get_live_disruptions" in plan:

        live_data = await get_live_disruptions(query=query)

        traced_state["live_data"] = live_data

        if live_data["status"] == "error":
            errors = list(traced_state.get("errors", []))
            errors.append(
                f"{live_data['tool_name']} failed: {live_data['error']}"
            )
            traced_state["errors"] = errors

    # -------------------------
    # Trip planner
    # -------------------------
    if "plan_simple_trip" in plan:

        trip_data = await plan_simple_trip_tool(query=query)

        traced_state["trip_data"] = trip_data

        if trip_data["status"] == "error":
            errors = list(traced_state.get("errors", []))
            errors.append(
                f"{trip_data['tool_name']} failed: {trip_data['error']}"
            )
            traced_state["errors"] = errors

    return traced_state
    

async def llm_explainer(state: AgentState) -> AgentState:
    """
    Optional LLM explanation node.
    Kept for experimentation/logging, not trusted as final trip answer.
    """
    traced_state: AgentState = {
        **state,
        "trace": append_trace(state, "llm_explainer"),
    }

    if traced_state.get("task_type") != "trip_plan":
        return traced_state

    trip_data = traced_state.get("trip_data")
    if not trip_data or trip_data["status"] == "error":
        return traced_state

    planner_data = trip_data["data"]

    try:
        prompt = build_trip_explanation_prompt(
            user_query=traced_state.get("user_query", ""),
            planner_data=planner_data,
        )
        llm_answer = await call_ollama(prompt)

        if not llm_answer or looks_unsafe_for_trip_response(llm_answer):
            llm_answer = ""

        return {
            **traced_state,
            "llm_answer": llm_answer,
            "debug": {
                **traced_state.get("debug", {}),
                "llm_used": True,
                "llm_answer_available": bool(llm_answer),
            },
        }

    except Exception as e:
        errors = list(traced_state.get("errors", []))
        errors.append(f"llm_explainer failed: {str(e)}")
        return {
            **traced_state,
            "errors": errors,
            "debug": {
                **traced_state.get("debug", {}),
                "llm_used": True,
                "llm_answer_available": False,
            },
        }


async def response_builder(state: AgentState) -> AgentState:

    plan = state.get("plan", [])
    user_profile = state.get("user_profile", {})

    traced_state: AgentState = {
        **state,
        "trace": append_trace(state, "response_builder"),
    }

    responses = []

    # ------------------------
    # Preference response
    # ------------------------
    if "update_preferences" in plan:

        debug = traced_state.get("debug", {})

        if debug.get("preference_reset"):
            responses.append("Your travel preferences have been cleared.")

        elif debug.get("preference_updates"):

            updates = debug["preference_updates"]

            parts = []

            if updates.get("prefer_mode"):
                parts.append(f"prefer_mode={updates['prefer_mode']}")

            if updates.get("avoid_transfers"):
                parts.append("avoid_transfers=True")

            if updates.get("prefer_direct"):
                parts.append("prefer_direct=True")

            if parts:
                responses.append(
                    "I updated your travel preferences: " + ", ".join(parts) + "."
                )

    # ------------------------
    # Disruption response
    # ------------------------
    if "get_live_disruptions" in plan:

        live_data = traced_state.get("live_data")

        if live_data and live_data["status"] == "success":

            alerts = live_data["data"].get("alerts", [])

            if not alerts:
                responses.append(
                    f"No active disruptions reported in {live_data['source']}."
                )

            else:

                lines = []

                for alert in alerts:
                    lines.append(
                        f"{alert['operator']} {alert['route']}: {alert['message']} "
                        f"(severity: {alert['severity']})"
                    )

                responses.append(
                    "Current disruptions:\n- " + "\n- ".join(lines)
                )

    # ------------------------
    # Trip planning response
    # ------------------------
    if "plan_simple_trip" in plan:

        trip_data = traced_state.get("trip_data")

        if trip_data and trip_data["status"] != "error":

            ranked_data = rank_trip_result(trip_data["data"], user_profile)

            trip_text = format_trip_result_grounded(ranked_data, user_profile)

            responses.append(trip_text)

    # ------------------------
    # Final response
    # ------------------------
    if not responses:

        responses.append(
            "I can currently help with disruption checks, simple trip planning, and saving travel preferences."
        )

    final_text = "\n\n".join(responses)

    return {
        **traced_state,
        "response_text": final_text,
    }