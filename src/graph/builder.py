from langgraph.graph import START, END, StateGraph

from src.graph.state import AgentState
from src.graph.nodes import planner_llm, tool_executor, llm_explainer, response_builder


def route_after_tools(state: AgentState):

    plan = state.get("plan", [])

    if "plan_simple_trip" in plan:
        return "llm_explainer"

    return "response_builder"


def build_graph():

    graph = StateGraph(AgentState)

    graph.add_node("planner_llm", planner_llm)
    graph.add_node("tool_executor", tool_executor)
    graph.add_node("llm_explainer", llm_explainer)
    graph.add_node("response_builder", response_builder)

    graph.add_edge(START, "planner_llm")
    graph.add_edge("planner_llm", "tool_executor")

    graph.add_conditional_edges(
        "tool_executor",
        route_after_tools,
        {
            "llm_explainer": "llm_explainer",
            "response_builder": "response_builder",
        },
    )

    graph.add_edge("llm_explainer", "response_builder")
    graph.add_edge("response_builder", END)

    return graph.compile()