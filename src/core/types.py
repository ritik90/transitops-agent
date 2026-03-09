from typing import Any, Literal, TypedDict


ToolStatus = Literal["success", "error"]


class ToolResult(TypedDict):
    status: ToolStatus
    tool_name: str
    source: str
    timestamp: str
    data: dict[str, Any]
    error: str | None