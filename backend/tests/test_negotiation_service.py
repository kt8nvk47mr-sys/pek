"""Tests for NegotiationService CRUD."""
import json
import os
import sqlite3
from pathlib import Path
from unittest.mock import MagicMock
import pytest

from backend.services.negotiation_service import (
    NegotiationService,
    NotFoundError,
    ValidationError,
)

# Module paths where get_conn is used (after refactoring to negotiation/ package)
_CONN_PATCH_PATHS = [
    "backend.services.negotiation.catalog.get_conn",
    "backend.services.negotiation.analytics.get_conn",
    "backend.services.negotiation.training.get_conn",
    "backend.services.negotiation.audio.get_conn",
    "backend.services.negotiation.knowledge.get_conn",
]


@pytest.fixture
def db():
    """In-memory DB with negotiation tables."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE opponents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            name TEXT NOT NULL,
            role TEXT,
            company TEXT,
            contact_info TEXT,
            notes TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE negotiations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER NOT NULL,
            date TEXT,
            topic TEXT,
            our_goals TEXT,
            outcome TEXT,
            notes TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE opponent_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER NOT NULL,
            negotiation_style TEXT,
            pressure_tactics TEXT,
            weaknesses TEXT,
            strengths TEXT,
            communication_patterns TEXT,
            risk_tolerance TEXT,
            trigger_topics TEXT,
            concession_patterns TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE suppliers (
            supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE audio_recordings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            negotiation_id INTEGER NOT NULL,
            file_path TEXT,
            format TEXT,
            duration_sec REAL,
            transcription_status TEXT DEFAULT 'pending'
        )
    """)
    conn.execute("""
        CREATE TABLE transcripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recording_id INTEGER NOT NULL,
            text TEXT,
            language TEXT,
            word_count INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE transcript_segments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transcript_id INTEGER NOT NULL,
            text TEXT,
            start_time REAL,
            end_time REAL
        )
    """)
    conn.execute("""
        CREATE TABLE negotiation_strategies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER NOT NULL,
            scenario TEXT,
            recommended_approach TEXT,
            dos_and_donts TEXT,
            opening_lines TEXT,
            concessions_strategy TEXT,
            key_arguments TEXT,
            topics_to_avoid TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE simulation_sessions (
            id TEXT PRIMARY KEY,
            user_id INTEGER,
            opponent_id INTEGER NOT NULL,
            scenario TEXT,
            messages TEXT,
            score REAL,
            feedback TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE opponent_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            negotiation_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            text TEXT NOT NULL,
            category TEXT DEFAULT 'insight',
            sentiment REAL,
            importance INTEGER DEFAULT 3,
            linked_segment_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE reference_examples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER,
            transcript_segment_id INTEGER,
            context TEXT,
            action TEXT NOT NULL,
            outcome TEXT,
            tags TEXT,
            confirmed_by TEXT,
            is_confirmed INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE purchases (
            purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            date TEXT,
            material TEXT,
            volume_tons REAL,
            price_per_ton REAL,
            total_cost REAL,
            currency TEXT DEFAULT 'RUB',
            status TEXT DEFAULT 'delivered'
        )
    """)
    conn.execute("""
        CREATE TABLE contracts (
            contract_id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            contract_number TEXT,
            start_date TEXT,
            end_date TEXT,
            status TEXT DEFAULT 'active'
        )
    """)
    conn.commit()
    yield conn
    conn.close()


@pytest.fixture
def svc(db, monkeypatch):
    """Service with in-memory DB."""
    for path in _CONN_PATCH_PATHS:
        monkeypatch.setattr(path, lambda: _ctx(db))
    return NegotiationService()


class _ctx:
    """Context manager that yields the given connection."""
    def __init__(self, conn):
        self._conn = conn
    def __enter__(self):
        return self._conn
    def __exit__(self, *a):
        pass


class TestOpponents:
    def test_create_and_get(self, svc):
        oid = svc.create_opponent("Иван", "Директор", "Росалюминий")
        opp = svc.get_opponent(oid)
        assert opp["name"] == "Иван"
        assert opp["company"] == "Росалюминий"

    def test_list_opponents(self, svc):
        svc.create_opponent("A", "Роль", "Компания")
        svc.create_opponent("B", "Роль", "Компания")
        assert len(svc.list_opponents()) == 2

    def test_update_opponent(self, svc):
        oid = svc.create_opponent("A", "Роль", "Компания")
        svc.update_opponent(oid, name="B")
        assert svc.get_opponent(oid)["name"] == "B"

    def test_delete_opponent(self, svc):
        oid = svc.create_opponent("A", "Роль", "Компания")
        svc.delete_opponent(oid)
        with pytest.raises(NotFoundError):
            svc.get_opponent(oid)

    def test_get_not_found(self, svc):
        with pytest.raises(NotFoundError):
            svc.get_opponent(999)

    def test_create_empty_name_raises(self, svc):
        with pytest.raises(ValidationError):
            svc.create_opponent("", "Роль", "Компания")

    def test_update_no_fields_raises(self, svc):
        oid = svc.create_opponent("A", "Роль", "Компания")
        with pytest.raises(ValidationError):
            svc.update_opponent(oid)


class TestNegotiations:
    def test_create_and_list(self, svc):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        negs = svc.list_negotiations()
        assert len(negs) == 1
        assert negs[0]["topic"] == "Тема"

    def test_list_by_opponent(self, svc):
        o1 = svc.create_opponent("A", "Роль", "Компания")
        o2 = svc.create_opponent("B", "Роль", "Компания")
        svc.create_negotiation(o1, "2025-01-01", "Тема1")
        svc.create_negotiation(o2, "2025-01-02", "Тема2")
        assert len(svc.list_negotiations(opponent_id=o1)) == 1

    def test_create_missing_fields_raises(self, svc):
        oid = svc.create_opponent("A", "Роль", "Компания")
        with pytest.raises(ValidationError):
            svc.create_negotiation(oid, "", "")

    def test_get_deal_history(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания", supplier_id=1)
        db.execute(
            "INSERT INTO purchases (supplier_id, date, material, volume_tons, price_per_ton, total_cost) VALUES (1, '2025-01-01', 'пек', 100, 50000, 5000000)"
        )
        db.execute(
            "INSERT INTO contracts (supplier_id, contract_number, start_date, end_date) VALUES (1, 'CTR-001', '2025-01-01', '2025-12-31')"
        )
        db.commit()
        deals = svc.get_deal_history(oid)
        assert len(deals) == 1
        assert deals[0]["material"] == "пек"
        assert deals[0]["contract_number"] == "CTR-001"

    def test_get_deal_history_empty(self, svc):
        deals = svc.get_deal_history(999)
        assert deals == []


class TestAudio:
    def test_upload_and_list_recordings(self, svc, monkeypatch):
        monkeypatch.setattr("backend.services.negotiation.audio.DB_PATH", Path(":memory:"))
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        rid = svc.upload_audio(nid, "test.wav", b"fake-audio")
        recordings = svc.list_recordings(nid)
        assert len(recordings) == 1
        assert recordings[0]["id"] == rid

    def test_upload_stores_file(self, svc, tmp_path, monkeypatch):
        monkeypatch.setattr("backend.services.negotiation.audio.DB_PATH", tmp_path / "dummy.db")
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        rid = svc.upload_audio(nid, "test.wav", b"fake-audio-data")
        recordings = svc.list_recordings(nid)
        assert recordings[0]["format"] == "wav"
        assert recordings[0]["transcription_status"] == "pending"

    def test_transcribe_success(self, svc, tmp_path, monkeypatch):
        monkeypatch.setattr("backend.services.negotiation.audio.DB_PATH", tmp_path / "dummy.db")
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        audio_file = tmp_path / "test.wav"
        audio_file.write_bytes(b"fake-audio")
        rid = svc.upload_audio(nid, "test.wav", audio_file.read_bytes())

        mock_result = {
            "text": "Привет, как дела?",
            "language": "ru",
            "duration": 2.0,
            "segments": [
                {"start": 0.0, "end": 1.0, "text": "Привет,"},
                {"start": 1.0, "end": 2.0, "text": "как дела?"},
            ],
        }
        monkeypatch.setattr(
            "backend.integrations.whisper_service.transcribe_audio",
            lambda path: mock_result,
        )
        result = svc.transcribe(rid)
        assert result["word_count"] == 3
        assert result["segments_count"] == 2

        recordings = svc.list_recordings(nid)
        assert recordings[0]["transcription_status"] == "completed"

        transcripts = svc.list_transcripts(nid)
        assert len(transcripts) == 1

    def test_transcribe_failure_marks_failed(self, svc, tmp_path, monkeypatch):
        monkeypatch.setattr("backend.services.negotiation.audio.DB_PATH", tmp_path / "dummy.db")
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        audio_file = tmp_path / "test.wav"
        audio_file.write_bytes(b"fake-audio")
        rid = svc.upload_audio(nid, "test.wav", audio_file.read_bytes())

        def fail_transcribe(path):
            raise RuntimeError("Whisper API error")

        monkeypatch.setattr(
            "backend.integrations.whisper_service.transcribe_audio",
            fail_transcribe,
        )
        with pytest.raises(ValidationError, match="Transcription failed"):
            svc.transcribe(rid)

        recordings = svc.list_recordings(nid)
        assert recordings[0]["transcription_status"] == "failed"

    def test_transcribe_file_not_on_disk(self, svc, tmp_path, monkeypatch):
        monkeypatch.setattr("backend.services.negotiation.audio.DB_PATH", tmp_path / "dummy.db")
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        rid = svc.upload_audio(nid, "test.wav", b"fake-audio")
        # Remove the file from disk
        recordings = svc.list_recordings(nid)
        os.remove(recordings[0]["file_path"])
        with pytest.raises(ValidationError, match="not found on disk"):
            svc.transcribe(rid)

    def test_list_recordings_empty(self, svc):
        assert svc.list_recordings(999) == []

    def test_list_segments_empty(self, svc):
        assert svc.list_segments(999) == []

    def test_list_transcripts_empty(self, svc):
        assert svc.list_transcripts(999) == []

    def test_transcribe_not_found(self, svc):
        with pytest.raises(NotFoundError):
            svc.transcribe(999)


class TestAnalytics:
    def test_get_profile_none(self, svc):
        assert svc.get_profile(999) is None

    def test_compare_too_few(self, svc):
        oid = svc.create_opponent("A", "Роль", "Компания")
        with pytest.raises(ValidationError):
            svc.compare_opponents([oid])

    def test_compare_two(self, svc):
        o1 = svc.create_opponent("A", "Роль", "Компания")
        o2 = svc.create_opponent("B", "Роль", "Компания")
        result = svc.compare_opponents([o1, o2])
        assert len(result) == 2
        assert result[0]["name"] == "A"

    def test_get_strategy_not_found(self, svc):
        with pytest.raises(NotFoundError):
            svc.get_strategy(999)

    def test_get_recommendations_not_found(self, svc):
        with pytest.raises(NotFoundError):
            svc.get_recommendations(999)

    def test_analyze_opponent_success(self, svc, db, monkeypatch):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        db.execute(
            "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 'test.wav', 'wav', 'completed')",
            (nid,),
        )
        db.execute(
            "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (1, 'Давайте обсудим условия поставки пека. Цена слишком высокая.', 'ru', 10)",
        )
        db.commit()

        mock_profile = {
            "negotiation_style": "aggressive",
            "pressure_tactics": ["time pressure", "competitor leverage"],
            "weaknesses": ["needs quick deal", "limited alternatives"],
            "strengths": ["deep market knowledge"],
            "communication_patterns": "direct and confrontational",
            "risk_tolerance": "high",
        }
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps(mock_profile)
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        result = svc.analyze_opponent(oid)
        assert result["negotiation_style"] == "aggressive"
        assert "time pressure" in result["pressure_tactics"]

        profile = svc.get_profile(oid)
        assert profile is not None
        assert profile["negotiation_style"] == "aggressive"

    def test_analyze_includes_negotiation_data(self, svc, db, monkeypatch):
        """Opponent analysis prompt should include negotiation topic/goals/outcome/notes."""
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-15", "Цена на глинозём")
        db.execute(
            "UPDATE negotiations SET our_goals = 'Снизить цену на 7%', outcome = 'Договорились на скидку 3%', notes = 'Оппонент упомянал рост себестоимости' WHERE id = ?",
            (nid,),
        )
        db.execute(
            "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 'test.wav', 'wav', 'completed')",
            (nid,),
        )
        db.execute(
            "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (1, 'Обсуждение цены на глинозём, стороны обменялись предложениями.', 'ru', 8)",
        )
        db.commit()

        mock_profile = {"negotiation_style": "mixed", "pressure_tactics": [], "weaknesses": [], "strengths": [], "communication_patterns": "calm", "risk_tolerance": "medium"}
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps(mock_profile)
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        svc.analyze_opponent(oid)

        call_args = mock_client.chat.completions.create.call_args
        prompt = call_args[1]["messages"][0]["content"]
        assert "Цена на глинозём" in prompt, "Negotiation topic missing from prompt"
        assert "Снизить цену на 7%" in prompt, "our_goals missing from prompt"
        assert "Договорились на скидку 3%" in prompt, "outcome missing from prompt"
        assert "рост себестоимости" in prompt, "notes missing from prompt"

    def test_analyze_opponent_preserves_old_transcripts(self, svc, db, monkeypatch):
        """Re-analyze should aggregate ALL transcripts, not just the latest."""
        oid = svc.create_opponent("A", "Роль", "Компания")

        # Two negotiations with transcripts before first analysis
        n1 = svc.create_negotiation(oid, "2025-01-01", "Тема1")
        db.execute(
            "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 'a1.wav', 'wav', 'completed')",
            (n1,),
        )
        db.execute(
            "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (1, 'TRANSCRIPT_ALPHA обсуждение условий контракта', 'ru', 5)",
        )
        n2 = svc.create_negotiation(oid, "2025-02-01", "Тема2")
        db.execute(
            "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 'a2.wav', 'wav', 'completed')",
            (n2,),
        )
        db.execute(
            "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (2, 'TRANSCRIPT_BETA переговоры о скидках', 'ru', 5)",
        )
        db.commit()

        mock_profile = {
            "negotiation_style": "aggressive",
            "pressure_tactics": [],
            "weaknesses": [],
            "strengths": [],
            "communication_patterns": "direct",
            "risk_tolerance": "high",
        }
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps(mock_profile)
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        # First analysis
        svc.analyze_opponent(oid)

        # Add a third negotiation after first analysis
        n3 = svc.create_negotiation(oid, "2025-03-01", "Тема3")
        db.execute(
            "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 'a3.wav', 'wav', 'completed')",
            (n3,),
        )
        db.execute(
            "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (3, 'TRANSCRIPT_GAMMA финальные условия поставки', 'ru', 5)",
        )
        db.commit()

        # Second analysis — should include ALL three transcripts
        svc.analyze_opponent(oid)

        # Grab the prompt from the second call
        second_call = mock_client.chat.completions.create.call_args
        prompt_sent = second_call[1]["messages"][0]["content"]

        assert "TRANSCRIPT_ALPHA" in prompt_sent, "First transcript missing from re-analyze prompt"
        assert "TRANSCRIPT_BETA" in prompt_sent, "Second transcript missing from re-analyze prompt"
        assert "TRANSCRIPT_GAMMA" in prompt_sent, "Third transcript missing from re-analyze prompt"

        # Old profile rows should NOT be deleted — at least 2 rows exist
        count = db.execute(
            "SELECT COUNT(*) FROM opponent_profiles WHERE opponent_id = ?", (oid,)
        ).fetchone()[0]
        assert count >= 2, f"Expected >=2 profile rows after re-analyze, got {count}"

    def test_get_strategy_success(self, svc, db, monkeypatch):
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance) VALUES (?, 'collaborative', '[\"silence\"]', '[\"indecisive\"]', '[\"patient\"]', 'calm', 'low')",
            (oid,),
        )
        db.commit()

        mock_strategy = {
            "recommended_approach": "Use collaborative framing",
            "dos_and_donts": {"do": ["listen"], "dont": ["rush"]},
            "opening_lines": "Let's find common ground",
            "concessions_strategy": "Concede on timeline, hold on price",
            "key_arguments": ["quality advantage"],
            "topics_to_avoid": ["competitor names"],
        }
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps(mock_strategy)
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        result = svc.get_strategy(oid, our_goals="снизить цену на 5%")
        assert result["recommended_approach"] == "Use collaborative framing"
        assert "listen" in result["dos_and_donts"]["do"]
        assert "quality advantage" in result["key_arguments"]
        assert "competitor names" in result["topics_to_avoid"]
        # Verify saved to DB
        saved = db.execute(
            "SELECT key_arguments, topics_to_avoid FROM negotiation_strategies WHERE opponent_id = ?",
            (oid,),
        ).fetchone()
        assert "quality advantage" in json.loads(saved[0])
        assert "competitor names" in json.loads(saved[1])

    def test_get_strategy_returns_cached(self, svc, db, monkeypatch):
        """Second call should return from DB without calling GPT."""
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance) VALUES (?, 'collaborative', '[]', '[]', '[]', 'calm', 'low')",
            (oid,),
        )
        # Pre-populate strategy in DB
        db.execute(
            """INSERT INTO negotiation_strategies
                (opponent_id, scenario, recommended_approach, dos_and_donts, opening_lines, concessions_strategy, key_arguments, topics_to_avoid)
            VALUES (?, 'general', 'Be collaborative', '{}', 'Hello', 'Hold price', '[]', '[]')""",
            (oid,),
        )
        db.commit()

        mock_client = MagicMock()
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        result = svc.get_strategy(oid)
        assert result["recommended_approach"] == "Be collaborative"
        # GPT should NOT be called
        mock_client.chat.completions.create.assert_not_called()

    def test_get_recommendations_success(self, svc, db, monkeypatch):
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance) VALUES (?, 'passive', '[]', '[]', '[]', 'quiet', 'low')",
            (oid,),
        )
        db.execute(
            "INSERT INTO negotiations (opponent_id, date, topic, outcome) VALUES (?, '2025-01-01', 'Цена пека', 'Согласовали скидку 2%')",
            (oid,),
        )
        db.commit()

        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "1. Начинайте с конкретного предложения.\n2. Используйте тишину как инструмент."
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        result = svc.get_recommendations(oid)
        assert "1." in result
        assert len(result) > 10


class TestTraining:
    def test_start_training_no_profile(self, svc):
        oid = svc.create_opponent("A", "Роль", "Компания")
        with pytest.raises(NotFoundError):
            svc.start_training(oid, "Сценарий")

    def test_continue_training_not_found(self, svc):
        with pytest.raises(NotFoundError):
            svc.continue_training("nonexistent", "msg")

    def test_evaluate_training_not_found(self, svc):
        with pytest.raises(NotFoundError):
            svc.evaluate_training("nonexistent")

    def test_get_session_not_found(self, svc):
        with pytest.raises(NotFoundError):
            svc.get_session("nonexistent")

    def test_get_history_empty(self, svc):
        assert svc.get_history() == []

    def test_get_stats_none(self, svc):
        assert svc.get_stats() is None

    def test_get_leaderboard_empty(self, svc):
        assert svc.get_leaderboard() == []

    def test_start_training_success(self, svc, db, monkeypatch):
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance) VALUES (?, 'aggressive', '[\"time pressure\"]', '[\"indecisive\"]', '[\"patient\"]', 'direct', 'high')",
            (oid,),
        )
        db.commit()

        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Давайте обсудим условия. Какая ваша первоначальная позиция?"
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        result = svc.start_training(oid, "Торг о цене пека")
        assert "session_id" in result
        assert result["scenario"] == "Торг о цене пека"
        assert len(result["messages"]) == 3  # system + user + assistant

    def test_continue_training_success(self, svc, db, monkeypatch):
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance) VALUES (?, 'aggressive', '[]', '[]', '[]', 'direct', 'high')",
            (oid,),
        )
        db.execute(
            "INSERT INTO simulation_sessions (id, opponent_id, scenario, messages) VALUES ('sess-1', ?, 'test', '[{\"role\":\"system\",\"content\":\"be opponent\"},{\"role\":\"user\",\"content\":\"start\"},{\"role\":\"assistant\",\"content\":\"hello\"}]')",
            (oid,),
        )
        db.commit()

        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Нет, цена слишком высокая. Предложите лучше."
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        reply = svc.continue_training("sess-1", "Мы можем предложить скидку 5%")
        assert "Высокая" in reply or "цена" in reply.lower() or len(reply) > 5

    def test_evaluate_training_success(self, svc, db, monkeypatch):
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO simulation_sessions (id, opponent_id, scenario, messages) VALUES ('sess-eval', ?, 'test', '[{\"role\":\"user\",\"content\":\"start\"},{\"role\":\"assistant\",\"content\":\"hello\"}]')",
            (oid,),
        )
        db.commit()

        mock_eval = {
            "tactic_score": 7,
            "argument_score": 6,
            "goal_achievement": 5,
            "overall_score": 6.0,
            "strengths": ["good opening"],
            "improvements": ["more pressure"],
            "recommendations": ["practice more"],
        }
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps(mock_eval)
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        result = svc.evaluate_training("sess-eval")
        assert result["overall_score"] == 6.0
        assert "good opening" in result["strengths"]

    def test_get_session_success(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO simulation_sessions (id, opponent_id, scenario, messages, score) VALUES ('sess-get', ?, 'test', '[]', 7.5)",
            (oid,),
        )
        db.commit()

        result = svc.get_session("sess-get")
        assert result["id"] == "sess-get"
        assert result["score"] == 7.5

    def test_get_history_with_data(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO simulation_sessions (id, opponent_id, scenario, score, messages) VALUES ('s1', ?, 'test', 8.0, '[]')",
            (oid,),
        )
        db.commit()

        history = svc.get_history(opponent_id=oid)
        assert len(history) == 1
        assert history[0]["score"] == 8.0

    def test_get_stats_with_data(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        db.execute(
            "INSERT INTO simulation_sessions (id, opponent_id, scenario, score, messages) VALUES ('s1', ?, 'test', 8.0, '[]')",
            (oid,),
        )
        db.execute(
            "INSERT INTO simulation_sessions (id, opponent_id, scenario, score, messages) VALUES ('s2', ?, 'test', 6.0, '[]')",
            (oid,),
        )
        db.commit()

        stats = svc.get_stats(opponent_id=oid)
        assert stats["total_sessions"] == 2
        assert stats["avg_score"] == 7.0

    def test_get_leaderboard_with_data(self, svc, db):
        o1 = svc.create_opponent("A", "Роль", "Компания")
        o2 = svc.create_opponent("B", "Роль", "Компания")
        db.execute(
            "INSERT INTO simulation_sessions (id, opponent_id, scenario, score, messages) VALUES ('s1', ?, 'test', 8.0, '[]')",
            (o1,),
        )
        db.execute(
            "INSERT INTO simulation_sessions (id, opponent_id, scenario, score, messages) VALUES ('s2', ?, 'test', 6.0, '[]')",
            (o2,),
        )
        db.commit()

        lb = svc.get_leaderboard()
        assert len(lb) == 2
        assert lb[0]["avg_score"] >= lb[1]["avg_score"]

    def test_full_business_scenario(self, svc, db, monkeypatch):
        mock_client = MagicMock()
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        # 1. Create opponent
        oid = svc.create_opponent("Иванов", "Директор", "Росалюминий")

        # 2. Create negotiation + transcript
        nid = svc.create_negotiation(oid, "2025-01-01", "Встреча по пеку")
        db.execute(
            "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 'test.wav', 'wav', 'completed')",
            (nid,),
        )
        db.execute(
            "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (1, 'Цена слишком высокая, давайте скидку. Конкуренты дешевле.', 'ru', 10)",
        )
        db.commit()

        # 3. Analyze opponent
        mock_profile = {
            "negotiation_style": "aggressive",
            "pressure_tactics": ["competitor leverage"],
            "weaknesses": ["needs volume"],
            "strengths": ["market knowledge"],
            "communication_patterns": "direct",
            "risk_tolerance": "high",
        }
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps(mock_profile)
        mock_client.chat.completions.create.return_value = mock_response

        profile = svc.analyze_opponent(oid)
        assert profile["negotiation_style"] == "aggressive"

        # 4. Start training
        mock_response.choices[0].message.content = "Давайте начнём. Какая ваша цена?"
        result = svc.start_training(oid, "Торг о пеке")
        session_id = result["session_id"]

        # 5. Continue training
        mock_response.choices[0].message.content = "Нет, слишком мало. Минимум 50000."
        reply = svc.continue_training(session_id, "Предлагаю 45000 за тонну")
        assert len(reply) > 0

        # 6. Evaluate
        mock_eval = {
            "tactic_score": 7, "argument_score": 6, "goal_achievement": 5,
            "overall_score": 6.0, "strengths": ["good"], "improvements": ["better"],
            "recommendations": ["more prep"],
        }
        mock_response.choices[0].message.content = json.dumps(mock_eval)
        eval_result = svc.evaluate_training(session_id)
        assert eval_result["overall_score"] == 6.0

        # 7. Check history + stats
        history = svc.get_history(opponent_id=oid)
        assert len(history) == 1

        stats = svc.get_stats(opponent_id=oid)
        assert stats["total_sessions"] == 1
        assert stats["avg_score"] == 6.0

        lb = svc.get_leaderboard()
        assert len(lb) == 1
        assert lb[0]["opponent_name"] == "Иванов"


class TestKnowledge:
    def test_add_and_list_notes(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        note_id = svc.add_note(nid, "Иван", "Он злится на тему объёмов", "trigger", sentiment=-0.5, importance=4)
        notes = svc.list_notes(nid)
        assert len(notes) == 1
        assert notes[0]["author"] == "Иван"
        assert notes[0]["category"] == "trigger"
        assert notes[0]["importance"] == 4

    def test_get_note(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        note_id = svc.add_note(nid, "Иван", "Текст")
        note = svc.get_note(note_id)
        assert note["text"] == "Текст"

    def test_delete_note(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        note_id = svc.add_note(nid, "Иван", "Текст")
        svc.delete_note(note_id)
        with pytest.raises(NotFoundError):
            svc.get_note(note_id)

    def test_aggregate_notes(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid1 = svc.create_negotiation(oid, "2025-01-01", "Встреча 1")
        nid2 = svc.create_negotiation(oid, "2025-02-01", "Встреча 2")
        svc.add_note(nid1, "Иван", "Заметка 1", importance=5)
        svc.add_note(nid2, "Пётр", "Заметка 2", importance=3)
        result = svc.aggregate_notes(oid)
        assert "Заметка 1" in result
        assert "Заметка 2" in result
        assert "Встреча 1" in result

    def test_add_note_empty_text_raises(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        with pytest.raises(ValidationError):
            svc.add_note(nid, "Иван", "")

    def test_list_notes_empty(self, svc):
        assert svc.list_notes(999) == []

    def test_get_notes_summary(self, svc, db, monkeypatch):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        svc.add_note(nid, "Иван", "Заметка для саммари")

        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "1. Ключевой инсайт: ..."
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
        monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

        result = svc.get_notes_summary(oid)
        assert "инсайт" in result.lower()


class TestReferenceExamples:
    def test_propose_and_confirm(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        ex_id = svc.propose_example(oid, "Использовал тишину как инструмент", outcome="Опонент снизил цену", tags=["silence", "pressure"])
        examples = svc.list_examples(oid, confirmed_only=True)
        assert len(examples) == 0  # not confirmed yet
        svc.confirm_example(ex_id, "Иван")
        examples = svc.list_examples(oid, confirmed_only=True)
        assert len(examples) == 1
        assert examples[0]["confirmed_by"] == "Иван"

    def test_list_unconfirmed(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        svc.propose_example(oid, "Действие")
        examples = svc.list_examples(oid, confirmed_only=False)
        assert len(examples) == 1

    def test_delete_example(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        ex_id = svc.propose_example(oid, "Действие")
        svc.delete_example(ex_id)
        assert svc.list_examples(oid, confirmed_only=False) == []

    def test_get_examples_context(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        ex_id = svc.propose_example(oid, "Использовал тишину", outcome="Скидка 3%", tags=["silence"])
        svc.confirm_example(ex_id, "Иван")
        ctx = svc.get_examples_context(oid)
        assert "тишину" in ctx
        assert "Скидка 3%" in ctx

    def test_get_examples_context_empty(self, svc):
        assert svc.get_examples_context(999) == ""


class TestTts:
    def test_list_voices(self, svc):
        voices = svc.list_voices()
        assert len(voices) >= 1
        assert "id" in voices[0]
