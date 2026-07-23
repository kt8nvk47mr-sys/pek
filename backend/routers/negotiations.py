"""Negotiations router — opponent management, meetings, audio upload."""
import json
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


@router.post("/opponents/{opponent_id}/analyze")
def analyze_opponent(opponent_id: int):
    """Generate behavioral profile from all transcripts of this opponent."""
    from backend.services.nlp_analysis import analyze_transcript
    
    conn = sqlite3.connect(str(DB_PATH))
    
    # Get all transcripts for this opponent
    rows = conn.execute("""
        SELECT t.text FROM transcripts t
        JOIN audio_recordings a ON t.recording_id = a.id
        JOIN negotiations n ON a.negotiation_id = n.id
        WHERE n.opponent_id = ?
    """, (opponent_id,)).fetchall()
    
    if not rows:
        conn.close()
        return {"error": "No transcripts found for this opponent"}
    
    # Combine all transcripts
    combined_text = "\n".join([r[0] for r in rows])
    
    # Analyze
    profile = analyze_transcript(combined_text)
    
    # Ensure opponent_profiles table exists
    conn.execute("""
        CREATE TABLE IF NOT EXISTS opponent_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER NOT NULL,
            negotiation_style TEXT,
            pressure_tactics TEXT,
            weaknesses TEXT,
            strengths TEXT,
            communication_patterns TEXT,
            risk_tolerance TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Save profile
    conn.execute("""
        INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        opponent_id,
        profile.get("negotiation_style"),
        json.dumps(profile.get("pressure_tactics", [])),
        json.dumps(profile.get("weaknesses", [])),
        json.dumps(profile.get("strengths", [])),
        profile.get("communication_patterns"),
        profile.get("risk_tolerance"),
    ))
    conn.commit()
    conn.close()
    
    return {"profile": profile, "message": "Profile generated and saved"}


@router.get("/opponents/{opponent_id}/strategy")
def get_strategy(opponent_id: int, our_goals: str | None = None):
    """Generate negotiation strategy based on opponent profile."""
    from backend.services.strategy_service import generate_strategy

    conn = sqlite3.connect(str(DB_PATH))

    opp = conn.execute("SELECT name FROM opponents WHERE id = ?", (opponent_id,)).fetchone()
    if not opp:
        conn.close()
        return {"error": "Opponent not found"}

    row = conn.execute(
        "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
        (opponent_id,),
    ).fetchone()
    if not row:
        conn.close()
        return {"error": "No profile found. Analyze opponent first."}

    profile = {
        "negotiation_style": row[2],
        "pressure_tactics": json.loads(row[3]) if row[3] else [],
        "weaknesses": json.loads(row[4]) if row[4] else [],
        "strengths": json.loads(row[5]) if row[5] else [],
        "communication_patterns": row[6],
        "risk_tolerance": row[7],
    }
    conn.close()

    strategy = generate_strategy(profile, opp[0], our_goals)

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute(
        """
        INSERT INTO negotiation_strategies
            (opponent_id, scenario, recommended_approach, dos_and_donts, opening_lines, concessions_strategy)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            opponent_id,
            our_goals or "general",
            strategy.get("recommended_approach"),
            json.dumps(strategy.get("dos_and_donts", {})),
            strategy.get("opening_lines"),
            strategy.get("concessions_strategy"),
        ),
    )
    conn.commit()
    conn.close()

    return {"strategy": strategy}


@router.get("/opponents/{opponent_id}/profile")
def get_opponent_profile(opponent_id: int):
    """Get latest profile for opponent."""
    df = run_query(f"SELECT * FROM opponent_profiles WHERE opponent_id = {opponent_id} ORDER BY created_at DESC LIMIT 1")
    if df is None or df.empty:
        return {"profile": None}
    record = df.iloc[0].to_dict()
    # Parse JSON fields
    for field in ["pressure_tactics", "weaknesses", "strengths"]:
        if record.get(field) and isinstance(record[field], str):
            record[field] = json.loads(record[field])
    return {"profile": record}


# --- Training mode ---

# In-memory store for active training sessions
_training_sessions: dict[str, list[dict]] = {}


@router.post("/training/start")
def start_training(opponent_id: int, scenario: str):
    from backend.services.virtual_opponent import start_session

    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute(
        "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
        (opponent_id,),
    ).fetchone()
    conn.close()

    if not row:
        return {"error": "No profile found. Analyze opponent first."}

    profile = {
        "negotiation_style": row[2],
        "pressure_tactics": json.loads(row[3]) if row[3] else [],
        "weaknesses": json.loads(row[4]) if row[4] else [],
        "strengths": json.loads(row[5]) if row[5] else [],
        "communication_patterns": row[6],
        "risk_tolerance": row[7],
    }

    messages = start_session(profile, scenario)

    import uuid
    session_id = str(uuid.uuid4())
    _training_sessions[session_id] = messages

    return {"session_id": session_id, "messages": messages, "scenario": scenario}


@router.post("/training/continue")
def continue_training(session_id: str, user_message: str):
    from backend.services.virtual_opponent import continue_conversation

    messages = _training_sessions.get(session_id)
    if not messages:
        return {"error": "Session not found. Start a new training session."}

    reply = continue_conversation(messages, user_message)
    return {"reply": reply, "messages": messages}


@router.post("/training/evaluate")
def evaluate_training(session_id: str):
    from backend.services.virtual_opponent import evaluate_session

    messages = _training_sessions.get(session_id)
    if not messages:
        return {"error": "Session not found. Start a new training session."}

    result = evaluate_session(messages)
    # Clean up session after evaluation
    _training_sessions.pop(session_id, None)
    return {"evaluation": result}
