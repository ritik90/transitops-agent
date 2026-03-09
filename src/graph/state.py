from typing import Any, TypedDict

from src.core.types import ToolResult


class AgentState(TypedDict, total=False):
    user_query: str
    resolved_query: str
    session_id: str
    user_profile: dict[str, Any]
    task_type: str
    plan: list[str]

    live_data: ToolResult
    trip_data: ToolResult
    llm_answer: str

    response_text: str
    errors: list[str]

    debug: dict[str, Any]
    trace: list[str]