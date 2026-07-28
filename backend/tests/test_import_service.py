"""Tests for import_service SQL injection protection."""
import pytest

from backend.services.import_service import (
    ALLOWED_TABLES,
    _validate_table_name,
    get_table_columns,
    import_csv,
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
