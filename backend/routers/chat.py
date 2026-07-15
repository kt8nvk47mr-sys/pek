"""Chat router: NL→SQL AI-ассистент."""
from fastapi import APIRouter

from ..models import ChatRequest, ChatResponse
from ..services.ai_service import generate_answer

router = APIRouter()


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = generate_answer(request.question, request.model)
    return ChatResponse(
        sql=result.get("sql"),
        answer=result.get("answer", ""),
        data=result.get("data"),
        error=result.get("error"),
    )
