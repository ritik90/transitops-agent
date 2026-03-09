from datetime import datetime, UTC

from src.core.types import ToolResult


def utc_now_iso() -> str:
    return datetime.now(UTC).isoformat()


def make_tool_success(
    tool_name: str,
    source: str,
    data: dict,
) -> ToolResult:
    return {
        "status": "success",
        "tool_name": tool_name,
        "source": source,
        "timestamp": utc_now_iso(),
        "data": data,
        "error": None,
    }


def make_tool_error(
    tool_name: str,
    source: str,
    error: str,
    data: dict | None = None,
) -> ToolResult:
    return {
        "status": "error",
        "tool_name": tool_name,
        "source": source,
        "timestamp": utc_now_iso(),
        "data": data or {},
        "error": error,
    }