from src.core.types import ToolResult
from src.core.utils import make_tool_error, make_tool_success
from src.services.transit_service import search_disruptions


async def get_live_disruptions(query: str = "") -> ToolResult:
    """
    Mock live transit disruption tool backed by local JSON data.
    Later this can be swapped with a real feed/API without changing the graph contract.
    """
    try:
        result = search_disruptions(query=query)

        return make_tool_success(
            tool_name="get_live_disruptions",
            source=result.get("source", "mock_transit_feed"),
            data=result,
        )

    except Exception as e:
        return make_tool_error(
            tool_name="get_live_disruptions",
            source="mock_transit_feed",
            error=str(e),
        )