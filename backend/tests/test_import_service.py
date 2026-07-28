"""Tests for import_service: SQL injection, CSV parsing, auto-mapping, validation."""
import sqlite3

import pytest

from backend.services.import_service import (
    ALLOWED_TABLES,
    _validate_table_name,
    detect_column_type,
    get_table_columns,
    import_csv,
    map_columns,
    parse_csv,
    validate_import,
)


class TestValidateTableName:
    """Whitelist validation for table_name."""

    def test_valid_table_accepted(self):
        """Known table name passes without error."""
        _validate_table_name("purchases")

    def test_all_allowed_tables_pass(self):
        """Every table in the whitelist passes validation."""
        for table in ALLOWED_TABLES:
            _validate_table_name(table)

    def test_malicious_table_blocked(self):
        """Arbitrary table name raises ValueError."""
        with pytest.raises(ValueError, match="Unknown table"):
            _validate_table_name("users; DROP TABLE purchases; --")

    def test_empty_name_blocked(self):
        """Empty string is not a valid table."""
        with pytest.raises(ValueError, match="Unknown table"):
            _validate_table_name("")

    def test_similar_name_blocked(self):
        """Table not in whitelist is blocked even if similar to real one."""
        with pytest.raises(ValueError, match="Unknown table"):
            _validate_table_name("purchase")

    def test_case_sensitive(self):
        """Table names are case-sensitive."""
        with pytest.raises(ValueError, match="Unknown table"):
            _validate_table_name("PURCHASES")


class TestGetTableColumns:
    """get_table_columns rejects unknown tables."""

    def test_unknown_table_raises(self, monkeypatch):
        """Calling with malicious table_name raises ValueError."""
        with pytest.raises(ValueError, match="Unknown table"):
            get_table_columns("evil_table")


class TestImportCsv:
    """import_csv rejects unknown tables."""

    def test_unknown_table_raises(self):
        """Import into unknown table raises ValueError."""
        with pytest.raises(ValueError, match="Unknown table"):
            import_csv("evil_table", "a,b\n1,2", [])


# ---------------------------------------------------------------------------
# parse_csv
# ---------------------------------------------------------------------------


class TestParseCsv:
    """CSV content parsing."""

    def test_valid_csv(self):
        content = "name,value\nfoo,100\nbar,200"
        result = parse_csv(content)

        assert result["headers"] == ["name", "value"]
        assert result["row_count"] == 2
        assert len(result["columns"]) == 2
        assert result["preview"] == [["foo", "100"], ["bar", "200"]]

    def test_empty_csv(self):
        result = parse_csv("")

        assert result == {"error": "Empty CSV file"}

    def test_single_row_csv(self):
        content = "a,b,c"
        result = parse_csv(content)

        assert result["headers"] == ["a", "b", "c"]
        assert result["row_count"] == 0

    def test_preview_limited_to_5(self):
        rows = "\n".join(f"v{i}" for i in range(10))
        content = f"col\n{rows}"
        result = parse_csv(content)

        assert len(result["preview"]) == 5

    def test_column_types_detected(self):
        content = "id,price,date,name\n1,10.5,2025-01-01,abc\n2,20.0,2025-02-01,def"
        result = parse_csv(content)

        types = {c["name"]: c["detected_type"] for c in result["columns"]}
        assert types["id"] == "integer"
        assert types["price"] == "real"
        assert types["date"] == "date"
        assert types["name"] == "text"


# ---------------------------------------------------------------------------
# detect_column_type
# ---------------------------------------------------------------------------


class TestDetectColumnType:
    """Column type detection from values."""

    def test_integer_detection(self):
        assert detect_column_type(["1", "2", "3"]) == "integer"

    def test_real_detection(self):
        assert detect_column_type(["1.5", "2.7", "3.0"]) == "real"

    def test_date_detection(self):
        assert detect_column_type(["2025-01-01", "2025-02-15"]) == "date"

    def test_text_fallback(self):
        assert detect_column_type(["hello", "world"]) == "text"

    def test_empty_values(self):
        assert detect_column_type([]) == "text"
        assert detect_column_type(["", ""]) == "text"

    def test_mixed_int_and_float_is_real(self):
        assert detect_column_type(["1", "2.5", "3"]) == "real"


# ---------------------------------------------------------------------------
# map_columns
# ---------------------------------------------------------------------------


class TestMapColumns:
    """Auto-mapping CSV columns to table columns."""

    def test_exact_match(self):
        csv_cols = [{"name": "date"}, {"name": "volume_tons"}]
        table_cols = [{"name": "date"}, {"name": "volume_tons"}, {"name": "price"}]

        result = map_columns(csv_cols, table_cols)

        assert result[0]["table_column"] == "date"
        assert result[0]["confidence"] == "exact"
        assert result[1]["table_column"] == "volume_tons"
        assert result[1]["confidence"] == "exact"

    def test_partial_match(self):
        csv_cols = [{"name": "volume"}]
        table_cols = [{"name": "volume_tons"}, {"name": "price"}]

        result = map_columns(csv_cols, table_cols)

        assert result[0]["table_column"] == "volume_tons"
        assert result[0]["confidence"] == "partial"

    def test_no_match(self):
        csv_cols = [{"name": "xyz"}]
        table_cols = [{"name": "date"}, {"name": "price"}]

        result = map_columns(csv_cols, table_cols)

        assert result[0]["table_column"] == ""
        assert result[0]["confidence"] == "none"


# ---------------------------------------------------------------------------
# validate_import
# ---------------------------------------------------------------------------


class TestValidateImport:
    """Pre-import validation."""

    def test_valid_mapping(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.execute("""
            CREATE TABLE suppliers (
                supplier_id TEXT PRIMARY KEY, name TEXT NOT NULL, region TEXT
            )
        """)
        conn.commit()

        from contextlib import contextmanager

        @contextmanager
        def mock_get_conn():
            yield conn

        monkeypatch.setattr("backend.services.db.get_conn", mock_get_conn)

        csv_data = {
            "headers": ["supplier_id", "name"],
            "columns": [{"name": "supplier_id"}, {"name": "name"}],
            "row_count": 1,
            "preview": [["S1", "Test"]],
        }
        mapping = [
            {"csv_column": "supplier_id", "table_column": "supplier_id", "confidence": "exact"},
            {"csv_column": "name", "table_column": "name", "confidence": "exact"},
        ]

        result = validate_import("suppliers", csv_data, mapping)

        assert result["valid"] is True
        assert len([i for i in result["issues"] if i["type"] == "error"]) == 0

        conn.close()

    def test_missing_required_column(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.execute("""
            CREATE TABLE suppliers (
                supplier_id TEXT PRIMARY KEY, name TEXT NOT NULL, region TEXT
            )
        """)
        conn.commit()

        from contextlib import contextmanager

        @contextmanager
        def mock_get_conn():
            yield conn

        monkeypatch.setattr("backend.services.db.get_conn", mock_get_conn)

        csv_data = {
            "headers": ["supplier_id"],
            "columns": [{"name": "supplier_id"}],
            "row_count": 1,
            "preview": [["S1"]],
        }
        mapping = [
            {"csv_column": "supplier_id", "table_column": "supplier_id", "confidence": "exact"},
        ]

        result = validate_import("suppliers", csv_data, mapping)

        assert result["valid"] is False
        errors = [i for i in result["issues"] if i["type"] == "error"]
        assert len(errors) == 1
        assert "name" in errors[0]["message"]

        conn.close()

    def test_unmapped_columns_info(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.execute("""
            CREATE TABLE suppliers (
                supplier_id TEXT PRIMARY KEY, name TEXT NOT NULL, region TEXT
            )
        """)
        conn.commit()

        from contextlib import contextmanager

        @contextmanager
        def mock_get_conn():
            yield conn

        monkeypatch.setattr("backend.services.db.get_conn", mock_get_conn)

        csv_data = {
            "headers": ["supplier_id", "name", "extra_col"],
            "columns": [{"name": "supplier_id"}, {"name": "name"}, {"name": "extra_col"}],
            "row_count": 1,
            "preview": [["S1", "Test", "x"]],
        }
        mapping = [
            {"csv_column": "supplier_id", "table_column": "supplier_id", "confidence": "exact"},
            {"csv_column": "name", "table_column": "name", "confidence": "exact"},
            {"csv_column": "extra_col", "table_column": "", "confidence": "none"},
        ]

        result = validate_import("suppliers", csv_data, mapping)

        assert result["valid"] is True
        infos = [i for i in result["issues"] if i["type"] == "info"]
        assert len(infos) == 1
        assert "extra_col" in infos[0]["message"]

        conn.close()
