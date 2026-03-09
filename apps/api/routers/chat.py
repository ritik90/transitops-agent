from fastapi import APIRouter

from apps.api.schemas.chat import ChatRequest, ChatResponse
from src.graph.builder import build_graph
from src.storage.history import save_conversation
from src.storage.history import save_conversation

router = APIRouter()
graph = build_graph()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    result = await graph.ainvoke(
        {
            "user_query": req.message,
            "session_id": req.session_id,
            "errors": [],
            "trace": [],
            "debug": {},
        }
    )

    save_conversation(
    req.session_id,
    req.message,
    result.get("response_text", "")
    )

    return ChatResponse(
        answer=result.get("response_text", "No response generated."),
        task_type=result.get("task_type"),
        errors=result.get("errors"),
        profile=result.get("user_profile"),
        trace=result.get("trace") if req.include_debug else None,
        debug=result.get("debug") if req.include_debug else None,
    )
