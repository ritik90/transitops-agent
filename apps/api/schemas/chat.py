from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"
    include_debug: bool = False


class ChatResponse(BaseModel):
    answer: str
    task_type: str | None = None
    errors: list[str] | None = None
    profile: dict | None = None
    trace: list[str] | None = None
    debug: dict | None = None