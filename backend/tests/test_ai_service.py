"""Tests for backend.services.ai_service."""
from unittest.mock import MagicMock, patch

import pytest

from services.ai_service import (
    build_messages,
    extract_sql,
    load_knowledge,
    validate_sql,
)


# ═══════════════════════════════════════════════════════════════════════════════
# extract_sql
# ═══════════════════════════════════════════════════════════════════════════════

class TestExtractSql:
    def test_from_code_block(self):
        text = "Вот запрос:\n```sql\nSELECT * FROM purchases\n```\nЭто все."
        result = extract_sql(text)
        assert result == "SELECT * FROM purchases"

    def test_from_bare_select(self):
        text = "Вот результат: SELECT COUNT(*) FROM purchases WHERE status = 'delivered'"
        result = extract_sql(text)
        assert result.startswith("SELECT COUNT(*)")

    def test_returns_none_when_no_sql(self):
        text = "Здесь нет SQL запроса вообще."
        result = extract_sql(text)
        assert result is None

    def test_multiline_code_block(self):
        text = """```sql
SELECT p.supplier_name, COUNT(*) AS cnt
FROM purchases p
WHERE p.status = 'delivered'
GROUP BY p.supplier_name
```"""
        result = extract_sql(text)
        assert "SELECT p.supplier_name" in result
        assert "GROUP BY" in result

    def test_code_block_with_surrounding_text(self):
        text = """Давайте посмотрим на данные.

```sql
SELECT * FROM inventory WHERE volume_tons < 100
```

Надеюсь это поможет."""
        result = extract_sql(text)
        assert result == "SELECT * FROM inventory WHERE volume_tons < 100"


# ═══════════════════════════════════════════════════════════════════════════════
# validate_sql
# ═══════════════════════════════════════════════════════════════════════════════

class TestValidateSql:
    def test_valid_select(self):
        valid, msg = validate_sql("SELECT * FROM purchases")
        assert valid is True
        assert msg == "OK"

    def test_rejects_drop(self):
        valid, msg = validate_sql("SELECT 1; DROP TABLE purchases")
        assert valid is False
        assert "DROP" in msg

    def test_rejects_delete(self):
        valid, msg = validate_sql("DELETE FROM purchases WHERE 1=1")
        assert valid is False

    def test_rejects_insert(self):
        valid, msg = validate_sql("INSERT INTO purchases VALUES ('x')")
        assert valid is False

    def test_rejects_update(self):
        valid, msg = validate_sql("UPDATE purchases SET status = 'x'")
        assert valid is False

    def test_rejects_alter(self):
        valid, msg = validate_sql("ALTER TABLE purchases ADD COLUMN x")
        assert valid is False

    def test_rejects_create(self):
        valid, msg = validate_sql("CREATE TABLE evil (id INT)")
        assert valid is False

    def test_allows_cte(self):
        valid, msg = validate_sql("WITH cte AS (SELECT 1) SELECT * FROM cte")
        # CTE starts with WITH — this is valid SQL (B5 fix)
        assert valid is True

    def test_case_insensitive(self):
        valid, msg = validate_sql("select * from purchases")
        assert valid is True

    def test_select_with_trailing_semicolon(self):
        valid, msg = validate_sql("SELECT * FROM purchases;")
        assert valid is True


# ═══════════════════════════════════════════════════════════════════════════════
# build_messages
# ═══════════════════════════════════════════════════════════════════════════════

class TestBuildMessages:
    def test_includes_system_prompt(self):
        messages = build_messages("test question", "schema text", knowledge=None)
        assert messages[0]["role"] == "system"
        assert "AI-аналитик" in messages[0]["content"]

    def test_includes_schema(self):
        messages = build_messages("q", "MY_SCHEMA_TEXT", knowledge=None)
        assert "MY_SCHEMA_TEXT" in messages[0]["content"]

    def test_includes_few_shot_examples(self):
        messages = build_messages("q", "s", knowledge=None)
        # system + 15 few-shot pairs (30) + 1 user question
        assert len(messages) >= 30

    def test_ends_with_user_question(self):
        messages = build_messages("Мой вопрос", "s", knowledge=None)
        assert messages[-1]["role"] == "user"
        assert messages[-1]["content"] == "Мой вопрос"

    def test_knowledge_appended_to_system(self):
        messages = build_messages("q", "s", knowledge="MY_KNOWLEDGE")
        assert "MY_KNOWLEDGE" in messages[0]["content"]


# ═══════════════════════════════════════════════════════════════════════════════
# load_knowledge
# ═══════════════════════════════════════════════════════════════════════════════

class TestLoadKnowledge:
    def test_returns_empty_when_dir_missing(self):
        from services.cache import clear_cache
        clear_cache()
        with patch("services.ai_service.KNOWLEDGE_DIR") as mock_dir:
            mock_dir.exists.return_value = False
            result = load_knowledge()
            assert result == ""

    def test_reads_priority_files(self, tmp_path):
        from services.cache import clear_cache
        clear_cache()
        (tmp_path / "TERMINOLOGY.md").write_text("термины", encoding="utf-8")
        (tmp_path / "QUALITY_STANDARDS.md").write_text("стандарты", encoding="utf-8")
        (tmp_path / "OTHER.md").write_text("другое", encoding="utf-8")
        with patch("services.ai_service.KNOWLEDGE_DIR", tmp_path):
            result = load_knowledge()
            assert "термины" in result
            assert "стандарты" in result
            assert "другое" not in result  # not a priority file


# ═══════════════════════════════════════════════════════════════════════════════
# generate_answer
# ═══════════════════════════════════════════════════════════════════════════════

class TestGenerateAnswer:
    def test_no_api_key(self):
        with patch("services.ai_service.os.getenv", return_value=""):
            from services.ai_service import generate_answer
            result = generate_answer("test")
            assert result["error"] is None
            assert result["sql"] is None
            assert "демо" in result["answer"].lower() or "попробуйте" in result["answer"].lower()

    def test_successful_answer(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "```sql\nSELECT COUNT(*) FROM purchases\n```"

        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response

        with patch("services.ai_service.os.getenv", return_value="fake-key"), \
             patch("services.ai_service._get_client", return_value=mock_client), \
             patch("services.ai_service.get_schema_description", return_value="schema"), \
             patch("services.ai_service.load_knowledge", return_value=""), \
             patch("services.ai_service.run_query") as mock_run_query:
            import pandas as pd
            mock_run_query.return_value = pd.DataFrame({"count": [42]})

            from services.ai_service import generate_answer
            result = generate_answer("Сколько закупок?")
            assert result["sql"] == "SELECT COUNT(*) FROM purchases"
            assert result["data"] == [{"count": 42}]
            assert result["error"] is None

    def test_api_error(self):
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("Rate limited")

        with patch("services.ai_service.os.getenv", return_value="fake-key"), \
             patch("services.ai_service._get_client", return_value=mock_client), \
             patch("services.ai_service.get_schema_description", return_value="schema"), \
             patch("services.ai_service.load_knowledge", return_value=""):
            from services.ai_service import generate_answer
            result = generate_answer("test")
            assert "Ошибка API" in result["error"]

    def test_no_sql_in_response(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Я не могу помочь с этим вопросом."

        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response

        with patch("services.ai_service.os.getenv", return_value="fake-key"), \
             patch("services.ai_service._get_client", return_value=mock_client), \
             patch("services.ai_service.get_schema_description", return_value="schema"), \
             patch("services.ai_service.load_knowledge", return_value=""):
            from services.ai_service import generate_answer
            result = generate_answer("Шутка")
            assert result["sql"] is None
            assert result["data"] is None
            assert result["error"] is None

    def test_invalid_sql_rejected(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "```sql\nDROP TABLE purchases\n```"

        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response

        with patch("services.ai_service.os.getenv", return_value="fake-key"), \
             patch("services.ai_service._get_client", return_value=mock_client), \
             patch("services.ai_service.get_schema_description", return_value="schema"), \
             patch("services.ai_service.load_knowledge", return_value=""):
            from services.ai_service import generate_answer
            result = generate_answer("Удали всё")
            assert result["sql"] == "DROP TABLE purchases"
            assert result["error"] is not None

    def test_query_execution_error(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "```sql\nSELECT * FROM nonexistent\n```"

        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response

        with patch("services.ai_service.os.getenv", return_value="fake-key"), \
             patch("services.ai_service._get_client", return_value=mock_client), \
             patch("services.ai_service.get_schema_description", return_value="schema"), \
             patch("services.ai_service.load_knowledge", return_value=""), \
             patch("services.ai_service.run_query", return_value=None):
            from services.ai_service import generate_answer
            result = generate_answer("test")
            assert result["error"] == "Ошибка выполнения SQL"
