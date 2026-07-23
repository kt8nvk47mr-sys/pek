"""Negotiations router — opponent management, meetings, audio upload."""
import os
import shutil
import sqlite3

from fastapi import APIRouter, UploadFile, File

from ..services.data_service import run_query, df_to_records
from ..services.db import DB_PATH

router = APIRouter()


@router.get("/opponents")
def list_opponents():
    df = run_query("""
        SELECT o.*, s.name as supplier_name
        FROM opponents o
        LEFT JOIN suppliers s ON o.supplier_id = s.supplier_id
        ORDER BY o.name
    """)
    return {"opponents": df_to_records(df) if df is not None else []}


@router.get("/opponents/{opponent_id}")
def get_opponent(opponent_id: int):
    df = run_query(f"SELECT * FROM opponents WHERE id = {opponent_id}")
    if df is None or df.empty:
        return {"error": "Opponent not found"}
    return df.iloc[0].to_dict()


@router.post("/opponents")
def create_opponent(
    name: str,
    role: str,
    company: str,
    supplier_id: int | None = None,
    contact_info: str | None = None,
    notes: str | None = None,
):
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO opponents (supplier_id, name, role, company, contact_info, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (supplier_id, name, role, company, contact_info, notes),
    )
    conn.commit()
    opponent_id = cursor.lastrowid
    conn.close()
    return {"id": opponent_id, "message": "Created"}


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
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    fields, values = [], []
    if name is not None:
        fields.append("name = ?")
        values.append(name)
    if role is not None:
        fields.append("role = ?")
        values.append(role)
    if company is not None:
        fields.append("company = ?")
        values.append(company)
    if supplier_id is not None:
        fields.append("supplier_id = ?")
        values.append(supplier_id)
    if contact_info is not None:
        fields.append("contact_info = ?")
        values.append(contact_info)
    if notes is not None:
        fields.append("notes = ?")
        values.append(notes)
    if not fields:
        conn.close()
        return {"error": "No fields to update"}
    values.append(opponent_id)
    cursor.execute(f"UPDATE opponents SET {', '.join(fields)} WHERE id = ?", values)
    conn.commit()
    conn.close()
    return {"message": "Updated"}


@router.delete("/opponents/{opponent_id}")
def delete_opponent(opponent_id: int):
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    cursor.execute("DELETE FROM opponents WHERE id = ?", (opponent_id,))
    conn.commit()
    conn.close()
    return {"message": "Deleted"}


@router.get("/negotiations")
def list_negotiations(opponent_id: int | None = None):
    query = """
        SELECT n.*, o.name as opponent_name
        FROM negotiations n
        JOIN opponents o ON n.opponent_id = o.id
    """
    if opponent_id:
        query += f" WHERE n.opponent_id = {opponent_id}"
    query += " ORDER BY n.date DESC"
    df = run_query(query)
    return {"negotiations": df_to_records(df) if df is not None else []}


@router.post("/negotiations")
def create_negotiation(
    opponent_id: int,
    date: str,
    topic: str,
    our_goals: str | None = None,
    outcome: str | None = None,
    notes: str | None = None,
):
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO negotiations (opponent_id, date, topic, our_goals, outcome, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (opponent_id, date, topic, our_goals, outcome, notes),
    )
    conn.commit()
    neg_id = cursor.lastrowid
    conn.close()
    return {"id": neg_id, "message": "Created"}


@router.get("/audio/{negotiation_id}")
def list_audio(negotiation_id: int):
    df = run_query(f"SELECT * FROM audio_recordings WHERE negotiation_id = {negotiation_id} ORDER BY id DESC")
    return {"recordings": df_to_records(df) if df is not None else []}


@router.post("/audio/upload")
def upload_audio(negotiation_id: int, file: UploadFile = File(...)):
    upload_dir = str(DB_PATH.parent / "uploads" / "audio")
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"neg_{negotiation_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    ext = file.filename.rsplit(".", 1)[-1] if "." in (file.filename or "") else ""
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status)
        VALUES (?, ?, ?, 'pending')
        """,
        (negotiation_id, file_path, ext),
    )
    conn.commit()
    recording_id = cursor.lastrowid
    conn.close()
    return {"id": recording_id, "file_path": file_path, "message": "Uploaded"}


@router.post("/audio/{recording_id}/transcribe")
def transcribe_recording(recording_id: int):
    from backend.integrations.whisper_service import transcribe_audio
    
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Get recording
    row = cursor.execute("SELECT file_path FROM audio_recordings WHERE id = ?", (recording_id,)).fetchone()
    if not row:
        conn.close()
        return {"error": "Recording not found"}
    
    file_path = row[0]
    if not os.path.exists(file_path):
        conn.close()
        return {"error": "Audio file not found"}
    
    # Transcribe
    result = transcribe_audio(file_path)
    
    # Save transcript
    cursor.execute("""
        INSERT INTO transcripts (recording_id, text, language, word_count)
        VALUES (?, ?, ?, ?)
    """, (recording_id, result["text"], result["language"], len(result["text"].split())))
    transcript_id = cursor.lastrowid
    
    # Save segments
    for seg in result["segments"]:
        cursor.execute("""
            INSERT INTO transcript_segments (transcript_id, text, start_time, end_time)
            VALUES (?, ?, ?, ?)
        """, (transcript_id, seg["text"], seg["start"], seg["end"]))
    
    # Update recording status
    cursor.execute("UPDATE audio_recordings SET transcription_status = 'completed' WHERE id = ?", (recording_id,))
    
    conn.commit()
    conn.close()
    
    return {
        "transcript_id": transcript_id,
        "word_count": len(result["text"].split()),
        "segments_count": len(result["segments"]),
    }
