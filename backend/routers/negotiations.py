"""Negotiations router — thin HTTP adapter delegating to NegotiationService."""
import json

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import FileResponse, StreamingResponse

from ..routers.auth import current_user_if_required, get_user_id
from ..services.negotiation_service import NegotiationService, NotFoundError, ValidationError

router = APIRouter(dependencies=[Depends(current_user_if_required)])
svc = NegotiationService()


# ── Opponents ────────────────────────────────────────────────────────────────


@router.get("/opponents")
def list_opponents():
    return {"opponents": svc.list_opponents()}


@router.get("/opponents/compare")
def compare_opponents(opponent_ids: str = Query(...)):
    ids = [int(x) for x in opponent_ids.split(",") if x.strip()]
    return {"comparison": svc.compare_opponents(ids)}


@router.get("/opponents/{opponent_id}")
def get_opponent(opponent_id: int):
    try:
        return svc.get_opponent(opponent_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/opponents")
def create_opponent(
    name: str,
    role: str,
    company: str,
    supplier_id: int | None = None,
    contact_info: str | None = None,
    notes: str | None = None,
):
    try:
        oid = svc.create_opponent(name, role, company, supplier_id, contact_info, notes)
        return {"id": oid, "message": "Created"}
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.put("/opponents/{opponent_id}")
def update_opponent(
    opponent_id: int,
    name: str | None = None,
    role: str | None = None,
    company: str | None = None,
    supplier_id: int | None = None,
    contact_info: str | None = None,
    notes: str | None = None,
):
    try:
        svc.update_opponent(opponent_id, name=name, role=role, company=company,
                            supplier_id=supplier_id, contact_info=contact_info, notes=notes)
        return {"message": "Updated"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.delete("/opponents/{opponent_id}")
def delete_opponent(opponent_id: int):
    try:
        svc.delete_opponent(opponent_id)
        return {"message": "Deleted"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ── Negotiations ─────────────────────────────────────────────────────────────


@router.get("/negotiations")
def list_negotiations(opponent_id: int | None = None):
    return {"negotiations": svc.list_negotiations(opponent_id)}


@router.post("/negotiations")
def create_negotiation(
    opponent_id: int,
    date: str,
    topic: str,
    our_goals: str | None = None,
    outcome: str | None = None,
    notes: str | None = None,
):
    try:
        nid = svc.create_negotiation(opponent_id, date, topic, our_goals, outcome, notes)
        return {"id": nid, "message": "Created"}
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


# ── Audio ────────────────────────────────────────────────────────────────────


@router.get("/audio/{negotiation_id}")
def list_audio(negotiation_id: int):
    return {"recordings": svc.list_recordings(negotiation_id)}


@router.post("/audio/upload")
def upload_audio(negotiation_id: int, file: UploadFile = File(...)):
    file_bytes = file.file.read()
    rid = svc.upload_audio(negotiation_id, file.filename or "unknown", file_bytes)
    return {"id": rid, "message": "Uploaded"}


@router.post("/audio/{recording_id}/transcribe")
def transcribe_recording(recording_id: int):
    try:
        return svc.transcribe(recording_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/negotiations/{negotiation_id}/transcripts")
def list_transcripts(negotiation_id: int):
    return {"transcripts": svc.list_transcripts(negotiation_id)}


@router.get("/transcripts/{transcript_id}/segments")
def list_segments(transcript_id: int):
    return {"segments": svc.list_segments(transcript_id)}


# ── Analytics ────────────────────────────────────────────────────────────────


@router.get("/opponents/{opponent_id}/profile")
def get_opponent_profile(opponent_id: int):
    profile = svc.get_profile(opponent_id)
    return {"profile": profile}


@router.post("/opponents/{opponent_id}/analyze")
def analyze_opponent(opponent_id: int):
    try:
        profile = svc.analyze_opponent(opponent_id)
        return {"profile": profile, "message": "Profile generated and saved"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/opponents/{opponent_id}/strategy")
def get_strategy(opponent_id: int, our_goals: str | None = None):
    try:
        strategy = svc.get_strategy(opponent_id, our_goals)
        return {"strategy": strategy}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/opponents/{opponent_id}/ai-recommendations")
def get_ai_recommendations(opponent_id: int):
    try:
        recs = svc.get_recommendations(opponent_id)
        return {"recommendations": recs}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/opponents/{opponent_id}/deal-history")
def get_deal_history(opponent_id: int):
    return {"deals": svc.get_deal_history(opponent_id)}


# ── Notes ────────────────────────────────────────────────────────────────────


@router.post("/notes")
def add_note(
    negotiation_id: int,
    author: str,
    text: str,
    category: str = "insight",
    sentiment: float | None = None,
    importance: int = 3,
    linked_segment_id: int | None = None,
):
    try:
        nid = svc.add_note(negotiation_id, author, text, category, sentiment, importance, linked_segment_id)
        return {"id": nid, "message": "Created"}
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/notes/{negotiation_id}")
def list_notes(negotiation_id: int):
    return {"notes": svc.list_notes(negotiation_id)}


@router.delete("/notes/{note_id}")
def delete_note(note_id: int):
    try:
        svc.delete_note(note_id)
        return {"message": "Deleted"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/opponents/{opponent_id}/notes-aggregate")
def aggregate_notes(opponent_id: int):
    return {"aggregate": svc.aggregate_notes(opponent_id)}


@router.get("/opponents/{opponent_id}/notes-summary")
def notes_summary(opponent_id: int):
    try:
        return {"summary": svc.get_notes_summary(opponent_id)}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ── Reference Examples ───────────────────────────────────────────────────────


@router.post("/examples")
def propose_example(
    opponent_id: int,
    action: str,
    context: str | None = None,
    outcome: str | None = None,
    tags: str | None = None,
    transcript_segment_id: int | None = None,
):
    tag_list = [t.strip() for t in (tags or "").split(",") if t.strip()] or None
    eid = svc.propose_example(opponent_id, action, context, outcome, tag_list, transcript_segment_id)
    return {"id": eid, "message": "Proposed"}


@router.post("/examples/{example_id}/confirm")
def confirm_example(example_id: int, confirmed_by: str):
    try:
        svc.confirm_example(example_id, confirmed_by)
        return {"message": "Confirmed"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/opponents/{opponent_id}/examples")
def list_examples(opponent_id: int, confirmed_only: bool = True):
    return {"examples": svc.list_examples(opponent_id, confirmed_only)}


@router.delete("/examples/{example_id}")
def delete_example(example_id: int):
    try:
        svc.delete_example(example_id)
        return {"message": "Deleted"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ── Training ─────────────────────────────────────────────────────────────────


@router.post("/training/start")
def start_training(opponent_id: int, scenario: str, user: dict | None = Depends(current_user_if_required)):
    try:
        return svc.start_training(opponent_id, scenario, user_id=get_user_id(user))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/training/continue")
def continue_training(session_id: str, user_message: str):
    try:
        reply = svc.continue_training(session_id, user_message)
        return {"reply": reply}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/training/continue/stream")
def continue_training_stream(session_id: str, user_message: str):
    """SSE streaming for training chat."""
    def event_stream():
        try:
            for event_type, data in svc.continue_training_stream(session_id, user_message):
                if event_type == "token":
                    yield f"data: {json.dumps({'type': 'token', 'content': data})}\n\n"
                elif event_type == "done":
                    yield f"data: {json.dumps({'type': 'done', 'reply': data})}\n\n"
        except NotFoundError as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        except Exception:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Внутренняя ошибка сервера'})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/training/evaluate")
def evaluate_training(session_id: str, user: dict | None = Depends(current_user_if_required)):
    try:
        return {"evaluation": svc.evaluate_training(session_id, user_id=get_user_id(user))}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/training/hint")
def get_training_hint(session_id: str, opponent_id: int):
    try:
        return {"hint": svc.get_hint(session_id, opponent_id)}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/training/history")
def get_training_history(opponent_id: int | None = None, limit: int = 50, offset: int = 0):
    return {"sessions": svc.get_history(opponent_id, limit, offset)}


@router.get("/training/stats")
def get_training_stats(opponent_id: int | None = None):
    return {"stats": svc.get_stats(opponent_id)}


@router.get("/training/leaderboard")
def get_training_leaderboard():
    return {"leaderboard": svc.get_leaderboard()}


@router.get("/training/achievements")
def get_training_achievements(user: dict | None = Depends(current_user_if_required)):
    from ..services.badges import get_user_badges
    return {"achievements": get_user_badges(get_user_id(user))}


@router.get("/training/history/{session_id}")
def get_training_session(session_id: str):
    try:
        return {"session": svc.get_session(session_id)}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ── TTS ──────────────────────────────────────────────────────────────────────


@router.post("/tts/synthesize")
def synthesize_speech(text: str, voice: str = "male"):
    try:
        output_path = svc.synthesize(text, voice)
        return {"audio_path": output_path, "message": "Synthesized"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS failed: {e}")


@router.get("/tts/voices")
def list_voices():
    return {"voices": svc.list_voices()}


@router.get("/tts/audio")
def serve_tts_audio(path: str):
    try:
        return svc.serve_audio(path)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
