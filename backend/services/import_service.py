"""CSV import service: parse, validate, and insert data."""
import csv
import io
import logging
from typing import Any

logger = logging.getLogger("genbi.import")

ALLOWED_TABLES = frozenset({
    "purchases", "quality", "suppliers", "market_prices",
    "production_plan", "contracts", "inventory", "logistics",
    "budget_plan", "petroleum_coke", "contract_pricing_formulas",
})


def _validate_table_name(table_name: str) -> None:
    """Raise ValueError if table_name is not in whitelist."""
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Unknown table: {table_name}. Allowed: {sorted(ALLOWED_TABLES)}")


def get_table_columns(table_name: str) -> list[dict[str, Any]]:
    """Get column info for a table."""
    _validate_table_name(table_name)
    from .db import get_conn

    with get_conn() as conn:
        columns = []
        for row in conn.execute(f"PRAGMA table_info({table_name})"):
            columns.append({
                "name": row[1],
                "type": row[2],
                "notnull": row[3] == 1,
                "pk": row[5] == 1,
            })
        return columns


def parse_csv(file_content: str) -> dict[str, Any]:
    """Parse CSV content and return structure info."""
    reader = csv.reader(io.StringIO(file_content))
    rows = list(reader)

    if not rows:
        return {"error": "Empty CSV file"}

    headers = rows[0]
    data_rows = rows[1:]

    # Detect types for each column
    column_types = []
    for col_idx, header in enumerate(headers):
        values = [row[col_idx] for row in data_rows if col_idx < len(row)]
        col_type = detect_column_type(values)
        column_types.append({
            "name": header,
            "detected_type": col_type,
            "sample_values": values[:3],
            "non_null_count": sum(1 for v in values if v),
        })

    return {
        "headers": headers,
        "row_count": len(data_rows),
        "columns": column_types,
        "preview": data_rows[:5],
    }


def detect_column_type(values: list[str]) -> str:
    """Detect the type of a column from its values."""
    non_empty = [v for v in values if v]
    if not non_empty:
        return "text"

    # Try integer
    try:
        for v in non_empty:
            int(v)
        return "integer"
    except ValueError:
        pass

    # Try float
    try:
        for v in non_empty:
            float(v)
        return "real"
    except ValueError:
        pass

    # Try date
    import re
    date_pattern = r'^\d{4}-\d{2}-\d{2}'
    if all(re.match(date_pattern, v) for v in non_empty[:5]):
        return "date"

    return "text"


def map_columns(csv_columns: list[dict], table_columns: list[dict]) -> list[dict[str, str]]:
    """Auto-map CSV columns to table columns by name similarity."""
    table_col_names = [c["name"].lower() for c in table_columns]
    mapping = []

    for csv_col in csv_columns:
        csv_name = csv_col["name"].lower()
        # Exact match
        if csv_name in table_col_names:
            mapping.append({"csv_column": csv_col["name"], "table_column": csv_col["name"], "confidence": "exact"})
            continue
        # Partial match
        matches = [tc for tc in table_col_names if csv_name in tc or tc in csv_name]
        if matches:
            mapping.append({"csv_column": csv_col["name"], "table_column": matches[0], "confidence": "partial"})
        else:
            mapping.append({"csv_column": csv_col["name"], "table_column": "", "confidence": "none"})

    return mapping


def validate_import(table_name: str, csv_data: dict, mapping: list[dict]) -> dict[str, Any]:
    """Validate CSV data before import."""
    _validate_table_name(table_name)
    from .db import DB_PATH

    issues = []
    table_columns = get_table_columns(table_name)

    # Check required columns are mapped
    required = [c["name"] for c in table_columns if c["notnull"] and not c["pk"]]
    mapped_tables = {m["table_column"] for m in mapping if m["table_column"]}

    for req in required:
        if req not in mapped_tables:
            issues.append({"type": "error", "message": f"Required column '{req}' is not mapped"})

    # Check for unmapped CSV columns
    unmapped = [m["csv_column"] for m in mapping if not m["table_column"]]
    if unmapped:
        issues.append({"type": "info", "message": f"Unmapped columns will be skipped: {', '.join(unmapped)}"})

    return {
        "valid": all(i["type"] != "error" for i in issues),
        "issues": issues,
        "mapped_columns": len(mapped_tables),
        "total_columns": len(table_columns),
    }


def import_csv(table_name: str, file_content: str, mapping: list[dict]) -> dict[str, Any]:
    """Import CSV data into a table."""
    _validate_table_name(table_name)
    from .db import get_conn

    csv_data = parse_csv(file_content)
    if "error" in csv_data:
        return {"success": False, "error": csv_data["error"]}

    # Validate
    validation = validate_import(table_name, csv_data, mapping)
    if not validation["valid"]:
        return {"success": False, "errors": validation["issues"]}

    # Build insert query
    mapped = [m for m in mapping if m["table_column"]]
    columns = [m["table_column"] for m in mapped]
    placeholders = ", ".join(["?"] * len(columns))
    query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"

    # Insert rows
    with get_conn() as conn:
        inserted = 0
        errors = []

        try:
            for row in csv_data["preview"]:
                values = []
                for m in mapped:
                    csv_idx = csv_data["headers"].index(m["csv_column"])
                    val = row[csv_idx] if csv_idx < len(row) else None
                    values.append(val if val else None)
                try:
                    conn.execute(query, values)
                    inserted += 1
                except Exception as e:
                    errors.append(str(e))

            conn.commit()
        except Exception as e:
            conn.rollback()
            return {"success": False, "error": str(e)}

    return {
        "success": True,
        "inserted": inserted,
        "errors": errors,
        "total_rows": csv_data["row_count"],
    }
