from src.core.types import ToolResult
from src.core.utils import make_tool_error, make_tool_success
from src.services.transit_service import plan_simple_trip


async def plan_simple_trip_tool(query: str) -> ToolResult:
    """
    Simple trip planner tool backed by local mock stop/route data.
    """
    try:
        result = plan_simple_trip(query)

        return make_tool_success(
            tool_name="plan_simple_trip",
            source="mock_trip_planner",
            data=result,
        )

    except Exception as e:
        return make_tool_error(
            tool_name="plan_simple_trip",
            source="mock_trip_planner",
            error=str(e),
        )