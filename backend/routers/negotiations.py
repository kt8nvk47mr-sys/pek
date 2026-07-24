"""Negotiations router — opponent management, meetings, audio upload."""
import json
import os
import shutil
import sqlite3

from fastapi import APIRouter, UploadFile, File

from ..services.data_service import run_query, df_to_records
from ..services.db import DB_PATH

router = APIRouter()


def _run_query_params(sql: str, params: tuple = ()) -> list[dict]:
    """Execute parameterized SELECT query and return list of dicts."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def archive_old_training_sessions():
    """Archive training sessions older than 6 months."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        DELETE FROM simulation_sessions
        WHERE created_at < datetime('now', '-6 months')
        AND score IS NOT NULL
    """)
    conn.commit()
    conn.close()


@router.get("/opponents")
def list_opponents():
    df = run_query("""
        SELECT o.*, s.name as supplier_name,
               p.negotiation_style
        FROM opponents o
        LEFT JOIN suppliers s ON o.supplier_id = s.supplier_id
        LEFT JOIN (
            SELECT opponent_id, negotiation_style,
                   ROW_NUMBER() OVER (PARTITION BY opponent_id ORDER BY created_at DESC) as rn
            FROM opponent_profiles
        ) p ON o.id = p.opponent_id AND p.rn = 1
        ORDER BY o.name
    """)
    return {"opponents": df_to_records(df) if df is not None else []}


@router.get("/opponents/{opponent_id}")
def get_opponent(opponent_id: int):
    rows = _run_query_params("SELECT * FROM opponents WHERE id = ?", (opponent_id,))
    if not rows:
        return {"error": "Opponent not found"}
    return rows[0]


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
    if opponent_id:
        rows = _run_query_params(
            "SELECT n.*, o.name as opponent_name FROM negotiations n JOIN opponents o ON n.opponent_id = o.id WHERE n.opponent_id = ? ORDER BY n.date DESC",
            (opponent_id,),
        )
    else:
        rows = _run_query_params(
            "SELECT n.*, o.name as opponent_name FROM negotiations n JOIN opponents o ON n.opponent_id = o.id ORDER BY n.date DESC"
        )
    return {"negotiations": rows}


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
    rows = _run_query_params(
        "SELECT * FROM audio_recordings WHERE negotiation_id = ? ORDER BY id DESC",
        (negotiation_id,),
    )
    return {"recordings": rows}


@router.get("/negotiations/{negotiation_id}/transcripts")
def list_transcripts(negotiation_id: int):
    """Get all transcripts for a negotiation via its audio recordings."""
    rows = _run_query_params(
        """SELECT t.*, a.format, a.duration_sec
        FROM transcripts t
        JOIN audio_recordings a ON t.recording_id = a.id
        WHERE a.negotiation_id = ?
        ORDER BY t.created_at DESC""",
        (negotiation_id,),
    )
    return {"transcripts": rows}


@router.get("/transcripts/{transcript_id}/segments")
def list_segments(transcript_id: int):
    """Get all segments for a transcript with speaker labels and sentiment."""
    rows = _run_query_params(
        "SELECT * FROM transcript_segments WHERE transcript_id = ? ORDER BY start_time ASC",
        (transcript_id,),
    )
    return {"segments": rows}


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

    # Transcribe with error handling
    try:
        result = transcribe_audio(file_path)
    except Exception as e:
        cursor.execute("UPDATE audio_recordings SET transcription_status = 'failed' WHERE id = ?", (recording_id,))
        conn.commit()
        conn.close()
        return {"error": f"Transcription failed: {str(e)}"}
    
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
    
    # Save profile (UPSERT — replace existing profile for this opponent)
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
    # Delete old profiles for this opponent (keep only the latest)
    conn.execute("""
        DELETE FROM opponent_profiles
        WHERE opponent_id = ? AND id != last_insert_rowid()
    """, (opponent_id,))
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
    rows = _run_query_params(
        "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
        (opponent_id,),
    )
    if not rows:
        return {"profile": None}
    record = rows[0]
    # Parse JSON fields
    for field in ["pressure_tactics", "weaknesses", "strengths"]:
        if record.get(field) and isinstance(record[field], str):
            record[field] = json.loads(record[field])
    return {"profile": record}


# --- Expanded Dossier ---


@router.get("/opponents/{opponent_id}/deal-history")
def get_deal_history(opponent_id: int):
    """Get deal history for an opponent from purchases/contracts tables."""
    rows = _run_query_params(
        """SELECT
            p.date,
            p.material,
            p.volume_tons,
            p.price_per_ton,
            p.total_cost,
            c.contract_number,
            c.start_date as contract_start,
            c.end_date as contract_end
        FROM purchases p
        LEFT JOIN contracts c ON p.supplier_id = c.supplier_id
        WHERE p.supplier_id = (SELECT supplier_id FROM opponents WHERE id = ?)
        ORDER BY p.date DESC
        LIMIT 50""",
        (opponent_id,),
    )
    return {"deals": rows}


@router.get("/opponents/compare")
def compare_opponents(opponent_ids: str):
    """Compare multiple opponents by their profiles."""
    ids = [int(x) for x in opponent_ids.split(",") if x.strip()]

    if len(ids) < 2:
        return {"error": "Need at least 2 opponent IDs to compare"}

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    comparison = []
    for opp_id in ids:
        opp = conn.execute("SELECT * FROM opponents WHERE id = ?", (opp_id,)).fetchone()
        if not opp:
            continue

        profile = conn.execute(
            "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
            (opp_id,),
        ).fetchone()

        stats = conn.execute(
            """SELECT
                COUNT(*) as sessions,
                AVG(score) as avg_score
            FROM simulation_sessions
            WHERE opponent_id = ? AND score IS NOT NULL""",
            (opp_id,),
        ).fetchone()

        comparison.append({
            "opponent_id": opp_id,
            "name": opp["name"],
            "company": opp["company"],
            "style": profile["negotiation_style"] if profile else None,
            "tactics": json.loads(profile["pressure_tactics"]) if profile and profile["pressure_tactics"] else [],
            "weaknesses": json.loads(profile["weaknesses"]) if profile and profile["weaknesses"] else [],
            "strengths": json.loads(profile["strengths"]) if profile and profile["strengths"] else [],
            "risk_tolerance": profile["risk_tolerance"] if profile else None,
            "sessions": stats["sessions"] if stats else 0,
            "avg_score": round(stats["avg_score"], 1) if stats and stats["avg_score"] else 0,
        })

    conn.close()
    return {"comparison": comparison}


@router.get("/opponents/{opponent_id}/ai-recommendations")
def get_ai_recommendations(opponent_id: int):
    """Generate AI recommendations for dealing with this opponent."""
    import openai as openai_mod

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    opp = conn.execute("SELECT * FROM opponents WHERE id = ?", (opponent_id,)).fetchone()
    if not opp:
        conn.close()
        return {"error": "Opponent not found"}

    profile = conn.execute(
        "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
        (opponent_id,),
    ).fetchone()

    deals = conn.execute(
        """SELECT topic, outcome, notes FROM negotiations
        WHERE opponent_id = ? ORDER BY date DESC LIMIT 5""",
        (opponent_id,),
    ).fetchall()

    conn.close()

    # Build context
    context = f"Оппонент: {opp['name']}, {opp['role']}, {opp['company']}\n"
    if profile:
        context += f"Стиль: {profile['negotiation_style']}\n"
        context += f"Тактики: {profile['pressure_tactics']}\n"
        context += f"Слабости: {profile['weaknesses']}\n"
        context += f"Сильные стороны: {profile['strengths']}\n"

    if deals:
        context += "\nПоследние встречи:\n"
        for d in deals:
            context += f"- {d['topic']}: {d['outcome']}\n"

    prompt = f"""Ты — опытный тренер по переговорам. Дай 3-5 конкретных рекомендаций по работе с этим оппонентом.

{context}

Рекомендации должны быть:
1. Конкретными (не общими фразами)
2. Основанными на профиле и истории
3. Практичными (что делать на следующей встрече)

Формат: нумерованный список с кратким обоснованием."""

    try:
        client = openai_mod.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.7,
        )
        recommendations = response.choices[0].message.content.strip()
    except Exception as e:
        recommendations = f"Ошибка генерации рекомендаций: {str(e)}"

    return {"recommendations": recommendations}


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

    # Save session to SQLite
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute(
        "INSERT INTO simulation_sessions (id, user_id, opponent_id, scenario, messages) VALUES (?, ?, ?, ?, ?)",
        (session_id, None, opponent_id, scenario, json.dumps(messages)),
    )
    conn.commit()
    conn.close()

    return {"session_id": session_id, "messages": messages, "scenario": scenario}


@router.post("/training/continue")
def continue_training(session_id: str, user_message: str):
    from backend.services.virtual_opponent import continue_conversation

    # Load session from SQLite
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM simulation_sessions WHERE id = ?", (session_id,)).fetchone()
    if not row:
        conn.close()
        return {"error": "Session not found. Start a new training session."}

    messages = json.loads(row["messages"])
    conn.close()

    reply = continue_conversation(messages, user_message)

    # Update session in SQLite
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("UPDATE simulation_sessions SET messages = ? WHERE id = ?", (json.dumps(messages), session_id))
    conn.commit()
    conn.close()

    return {"reply": reply, "messages": messages}


@router.post("/training/evaluate")
def evaluate_training(session_id: str):
    from backend.services.virtual_opponent import evaluate_session

    # Load session from SQLite
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM simulation_sessions WHERE id = ?", (session_id,)).fetchone()
    if not row:
        conn.close()
        return {"error": "Session not found. Start a new training session."}

    messages = json.loads(row["messages"])
    conn.close()

    result = evaluate_session(messages)

    # Save evaluation results and archive
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute(
        "UPDATE simulation_sessions SET score = ?, feedback = ? WHERE id = ?",
        (result.get("overall_score"), json.dumps(result), session_id),
    )
    conn.commit()
    conn.close()

    # Archive old sessions (runs periodically)
    archive_old_training_sessions()

    return {"evaluation": result}


@router.post("/training/hint")
def get_training_hint(session_id: str, opponent_id: int):
    """Generate a real-time hint during training based on opponent profile and conversation."""
    import openai as openai_mod

    messages = _training_sessions.get(session_id)
    if not messages:
        return {"error": "Session not found. Start a new training session."}

    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute(
        "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
        (opponent_id,),
    ).fetchone()
    conn.close()

    if not row:
        return {"hint": "Нет профиля оппонента. Сформируйте профиль перед тренировкой."}

    profile = {
        "negotiation_style": row[2],
        "pressure_tactics": json.loads(row[3]) if row[3] else [],
        "weaknesses": json.loads(row[4]) if row[4] else [],
        "strengths": json.loads(row[5]) if row[5] else [],
    }

    recent = [m for m in messages if m["role"] != "system"][-6:]
    conversation = "\n".join(f"{m['role']}: {m['content'][:200]}" for m in recent)

    prompt = f"""Ты — тренер по переговорам. Дай ОДНУ краткую подсказку (1-2 предложения) закупщику.

Профиль оппонента: стиль={profile['negotiation_style']}, тактики={profile['pressure_tactics']}, слабости={profile['weaknesses']}

Последние реплики:
{conversation}

Подсказка должна быть конкретной: что делать сейчас, чего избегать, какую тактику применить.
Верни ТОЛЬКО текст подсказки, без JSON и форматирования."""

    client = openai_mod.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=100,
        temperature=0.7,
    )
    return {"hint": response.choices[0].message.content.strip()}


# --- Training History ---


@router.get("/training/history")
def get_training_history(
    opponent_id: int | None = None,
    limit: int = 50,
    offset: int = 0,
):
    """Get training session history with optional filtering."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    if opponent_id:
        rows = conn.execute(
            """SELECT id, opponent_id, scenario, score, feedback, created_at
            FROM simulation_sessions
            WHERE opponent_id = ? AND score IS NOT NULL
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?""",
            (opponent_id, limit, offset),
        ).fetchall()
    else:
        rows = conn.execute(
            """SELECT id, opponent_id, scenario, score, feedback, created_at
            FROM simulation_sessions
            WHERE score IS NOT NULL
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?""",
            (limit, offset),
        ).fetchall()

    conn.close()
    return {"sessions": [dict(row) for row in rows]}


@router.get("/training/stats")
def get_training_stats(opponent_id: int | None = None):
    """Get training statistics for a user or specific opponent."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    if opponent_id:
        row = conn.execute(
            """SELECT
                COUNT(*) as total_sessions,
                AVG(score) as avg_score,
                MAX(score) as best_score,
                MIN(created_at) as first_session,
                MAX(created_at) as last_session
            FROM simulation_sessions
            WHERE opponent_id = ? AND score IS NOT NULL""",
            (opponent_id,),
        ).fetchone()
    else:
        row = conn.execute(
            """SELECT
                COUNT(*) as total_sessions,
                AVG(score) as avg_score,
                MAX(score) as best_score,
                MIN(created_at) as first_session,
                MAX(created_at) as last_session
            FROM simulation_sessions
            WHERE score IS NOT NULL"""
        ).fetchone()

    conn.close()

    if not row or row["total_sessions"] == 0:
        return {"stats": None}

    return {
        "stats": {
            "total_sessions": row["total_sessions"],
            "avg_score": round(row["avg_score"], 1) if row["avg_score"] else 0,
            "best_score": row["best_score"],
            "first_session": row["first_session"],
            "last_session": row["last_session"],
        }
    }


@router.get("/training/leaderboard")
def get_training_leaderboard():
    """Get leaderboard of all opponents by average score."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    rows = conn.execute(
        """SELECT
            o.id as opponent_id,
            o.name as opponent_name,
            o.company,
            COUNT(s.id) as sessions,
            ROUND(AVG(s.score), 1) as avg_score,
            MAX(s.score) as best_score
        FROM simulation_sessions s
        JOIN opponents o ON s.opponent_id = o.id
        WHERE s.score IS NOT NULL
        GROUP BY o.id
        ORDER BY avg_score DESC"""
    ).fetchall()

    conn.close()
    return {"leaderboard": [dict(row) for row in rows]}


@router.get("/training/history/{session_id}")
def get_training_session(session_id: str):
    """Get detailed training session with messages and evaluation."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    row = conn.execute(
        """SELECT s.*, o.name as opponent_name
        FROM simulation_sessions s
        JOIN opponents o ON s.opponent_id = o.id
        WHERE s.id = ?""",
        (session_id,),
    ).fetchone()

    conn.close()

    if not row:
        return {"error": "Session not found"}

    result = dict(row)
    if result.get("messages"):
        result["messages"] = json.loads(result["messages"])
    if result.get("feedback"):
        result["feedback"] = json.loads(result["feedback"])

    return {"session": result}


# --- Gamification ---


@router.get("/gamification/progress")
def get_gamification_progress(user_id: int = 1):
    """Get user's gamification progress (level, achievements, stats)."""
    from backend.services.gamification_service import get_user_progress
    return get_user_progress(user_id)


@router.post("/gamification/check")
def check_gamification_achievements(session_id: str, user_id: int = 1):
    """Check and unlock achievements after a training session."""
    from backend.services.gamification_service import check_achievements

    # Get session data
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT score, opponent_id FROM simulation_sessions WHERE id = ?",
        (session_id,),
    ).fetchone()

    if not row or not row["score"]:
        conn.close()
        return {"new_achievements": []}

    # Get opponent style
    opp = conn.execute(
        "SELECT negotiation_style FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
        (row["opponent_id"],),
    ).fetchone()
    conn.close()

    style = opp["negotiation_style"] if opp else "mixed"

    new_achievements = check_achievements(user_id, row["score"], style)
    return {"new_achievements": new_achievements}


@router.get("/gamification/achievements")
def list_achievements(user_id: int = 1):
    """List all available achievements and user's unlock status."""
    from backend.services.gamification_service import ACHIEVEMENTS

    conn = sqlite3.connect(str(DB_PATH))
    unlocked = {
        row[0]
        for row in conn.execute(
            "SELECT achievement_type FROM achievements WHERE user_id = ?", (user_id,)
        ).fetchall()
    }
    conn.close()

    achievements = []
    for ach_type, ach in ACHIEVEMENTS.items():
        achievements.append({
            "type": ach_type,
            "name": ach["name"],
            "description": ach["description"],
            "points": ach["points"],
            "unlocked": ach_type in unlocked,
        })

    return {"achievements": achievements}


@router.get("/gamification/levels")
def list_levels():
    """List all levels and their experience thresholds."""
    from backend.services.gamification_service import LEVELS, ACHIEVEMENTS

    levels = []
    for i, exp in enumerate(LEVELS):
        level_num = i + 1
        # Determine level name based on achievements
        if level_num <= 2:
            name = "Новичок"
        elif level_num <= 5:
            name = "Практикант"
        elif level_num <= 10:
            name = "Опытный"
        elif level_num <= 15:
            name = "Мастер"
        else:
            name = "Эксперт"

        levels.append({
            "level": level_num,
            "name": name,
            "experience_required": exp,
        })

    return {"levels": levels}


# --- Voice TTS ---


@router.post("/tts/synthesize")
def synthesize_speech(text: str, voice: str = "male"):
    """Convert text to speech using edge-tts."""
    from backend.integrations.tts_service import text_to_speech

    try:
        output_path = text_to_speech(text, voice)
        return {"audio_path": output_path, "message": "Synthesized"}
    except Exception as e:
        return {"error": f"TTS failed: {str(e)}"}


@router.get("/tts/voices")
def list_voices():
    """List available TTS voices."""
    from backend.integrations.tts_service import get_available_voices
    return {"voices": get_available_voices()}


@router.get("/tts/audio")
def serve_tts_audio(path: str):
    """Serve a TTS-generated audio file."""
    from fastapi.responses import FileResponse
    import os
    if not os.path.isfile(path):
        return {"error": "Audio not found"}
    return FileResponse(path, media_type="audio/mpeg")
