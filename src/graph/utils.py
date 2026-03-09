from src.graph.state import AgentState


def append_trace(state: AgentState, node_name: str) -> list[str]:
    trace = list(state.get("trace", []))
    trace.append(node_name)
    return trace