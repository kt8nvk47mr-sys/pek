"""Audio upload, transcription, and listing."""
from __future__ import annotations

import os

from ..db import DB_PATH, get_conn, row_to_dict
from .exceptions import NotFoundError, ValidationError


class AudioPipeline:
    """Audio upload, transcription, and listing operations."""

    def upload_audio(self, negotiation_id: int, filename: str, file_bytes: bytes) -> int:
        upload_dir = str(DB_PATH.parent / "uploads" / "audio")
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, f"neg_{negotiation_id}_{filename}")
        with open(file_path, "wb") as f:
            f.write(file_bytes)
        ext = filename.rsplit(".", 1)[-1] if "." in filename else ""
        with get_conn() as conn:
            cursor = conn.execute(
                """INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status)
                VALUES (?, ?, ?, 'pending')""",
                (negotiation_id, file_path, ext),
            )
            conn.commit()
            return cursor.lastrowid

    def transcribe(self, recording_id: int) -> dict:
        from ...integrations.whisper_service import transcribe_audio

        with get_conn() as conn:
            conn.row_factory = None
            row = conn.execute("SELECT file_path FROM audio_recordings WHERE id = ?", (recording_id,)).fetchone()
            if not row:
                raise NotFoundError(f"Recording {recording_id} not found")
            file_path = row[0]
            if not os.path.exists(file_path):
                raise ValidationError("Audio file not found on disk")

            try:
                result = transcribe_audio(file_path)
            except Exception as e:
                conn.execute("UPDATE audio_recordings SET transcription_status = 'failed' WHERE id = ?", (recording_id,))
                conn.commit()
                raise ValidationError(f"Transcription failed: {e}")

            cursor = conn.execute(
                """INSERT INTO transcripts (recording_id, text, language, word_count)
                VALUES (?, ?, ?, ?)""",
                (recording_id, result["text"], result["language"], len(result["text"].split())),
            )
            transcript_id = cursor.lastrowid
            for seg in result["segments"]:
                conn.execute(
                    """INSERT INTO transcript_segments (transcript_id, text, start_time, end_time)
                    VALUES (?, ?, ?, ?)""",
                    (transcript_id, seg["text"], seg["start"], seg["end"]),
                )
            conn.execute("UPDATE audio_recordings SET transcription_status = 'completed' WHERE id = ?", (recording_id,))
            conn.commit()
            return {
                "transcript_id": transcript_id,
                "word_count": len(result["text"].split()),
                "segments_count": len(result["segments"]),
            }

    def list_recordings(self, negotiation_id: int) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            cursor = conn.execute(
                "SELECT * FROM audio_recordings WHERE negotiation_id = ? ORDER BY id DESC",
                (negotiation_id,),
            )
            return [row_to_dict(cursor, row) for row in cursor.fetchall()]

    def list_transcripts(self, negotiation_id: int) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            cursor = conn.execute(
                """SELECT t.*, a.format, a.duration_sec
                FROM transcripts t
                JOIN audio_recordings a ON t.recording_id = a.id
                WHERE a.negotiation_id = ?
                ORDER BY t.created_at DESC""",
                (negotiation_id,),
            )
            return [row_to_dict(cursor, row) for row in cursor.fetchall()]

    def list_segments(self, transcript_id: int) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            cursor = conn.execute(
                "SELECT * FROM transcript_segments WHERE transcript_id = ? ORDER BY start_time ASC",
                (transcript_id,),
            )
            return [row_to_dict(cursor, row) for row in cursor.fetchall()]
