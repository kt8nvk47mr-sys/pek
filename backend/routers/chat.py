"""Chat router: NL→SQL AI-ассистент с streaming."""
import json
import os

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from ..models import ChatRequest, ChatResponse
from ..routers.auth import current_user_if_required
from ..services.ai_service import (
    generate_answer, build_messages,
    validate_sql, extract_sql, extract_navigation, strip_navigation,
)
from ..services.openai_client import get_client
from ..services.data_service import get_schema_description, run_query

router = APIRouter(dependencies=[Depends(current_user_if_required)])

MAX_STREAM_ROWS = 10000


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = generate_answer(request.question, request.model)
    return ChatResponse(
        sql=result.get("sql"),
        answer=result.get("answer", ""),
        data=result.get("data"),
        error=result.get("error"),
        navigation=result.get("navigation"),
    )


@router.post("/stream")
def chat_stream(request: ChatRequest):
    """Streaming LLM-ответ через SSE."""
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        async def err():
            yield f"data: {json.dumps({'type': 'error', 'message': 'Не настроен OPENAI_API_KEY'})}\n\n"
        return StreamingResponse(err(), media_type="text/event-stream")

    client = get_client()
    schema = get_schema_description()
    messages = build_messages(request.question, schema)

    def event_stream():
        try:
            stream = client.chat.completions.create(
                model=request.model,
                messages=messages,
                temperature=0.1,
                max_tokens=2000,
                stream=True,
            )
            full_reply = []
            for chunk in stream:
                delta = chunk.choices[0].delta
                if delta.content:
                    full_reply.append(delta.content)
                    yield f"data: {json.dumps({'type': 'token', 'content': delta.content})}\n\n"

            # After streaming: extract navigation, SQL, validate, execute
            reply = "".join(full_reply)
            navigation = extract_navigation(reply)

            sql = extract_sql(reply)
            if sql:
                valid, msg = validate_sql(sql)
                if valid:
                    df = run_query(sql)
                    data = df.head(MAX_STREAM_ROWS).to_dict(orient="records") if df is not None else None
                    yield f"data: {json.dumps({'type': 'sql', 'sql': sql})}\n\n"
                    if data is not None:
                        yield f"data: {json.dumps({'type': 'data', 'data': data})}\n\n"
                    else:
                        yield f"data: {json.dumps({'type': 'error', 'message': 'Ошибка выполнения SQL'})}\n\n"
                else:
                    yield f"data: {json.dumps({'type': 'error', 'message': msg})}\n\n"

            if navigation:
                yield f"data: {json.dumps({'type': 'navigation', 'navigation': navigation})}\n\n"

            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        except Exception:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Внутренняя ошибка сервера'})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
