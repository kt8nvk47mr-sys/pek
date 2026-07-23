"""Data quality validation service."""
import logging
import sqlite3
from typing import Any

logger = logging.getLogger("genbi.validation")


def validate_table(table_name: str) -> dict[str, Any]:
    """Validate a single table for data quality issues."""
    from .db import DB_PATH

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    issues: list[dict[str, str]] = []

    # Check table exists
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    if table_name not in tables:
        conn.close()
        return {"table": table_name, "exists": False, "issues": [{"type": "error", "message": f"Table '{table_name}' not found"}]}

    # Get row count
    total = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]

    # Get columns
    columns = [r[1] for r in conn.execute(f"PRAGMA table_info({table_name})").fetchall()]

    # Check for NULL values in important columns
    for col in columns:
        null_count = conn.execute(f"SELECT COUNT(*) FROM {table_name} WHERE {col} IS NULL").fetchone()[0]
        if null_count > 0:
            pct = round(null_count / total * 100, 1) if total else 0
            issues.append({
                "type": "warning",
                "column": col,
                "message": f"NULL values: {null_count}/{total} ({pct}%)",
            })

    # Check for empty strings
    for col in columns:
        empty_count = conn.execute(f"SELECT COUNT(*) FROM {table_name} WHERE {col} = ''").fetchone()[0]
        if empty_count > 0:
            pct = round(empty_count / total * 100, 1) if total else 0
            issues.append({
                "type": "info",
                "column": col,
                "message": f"Empty strings: {empty_count}/{total} ({pct}%)",
            })

    # Check for duplicates in primary key columns
    pk_columns = [r[1] for r in conn.execute(f"PRAGMA table_info({table_name})").fetchall() if r[5] == 1]
    for col in pk_columns:
        dup_count = conn.execute(f"SELECT COUNT(*) FROM (SELECT {col}, COUNT(*) c FROM {table_name} GROUP BY {col} HAVING c > 1)").fetchone()[0]
        if dup_count > 0:
            issues.append({
                "type": "error",
                "column": col,
                "message": f"Duplicate primary keys: {dup_count} duplicates",
            })

    # Check for negative values in numeric columns
    for col in columns:
        if any(x in col.lower() for x in ['volume', 'price', 'cost', 'amount', 'rate', 'pct', 'tons']):
            neg_count = conn.execute(f"SELECT COUNT(*) FROM {table_name} WHERE {col} < 0").fetchone()[0]
            if neg_count > 0:
                issues.append({
                    "type": "warning",
                    "column": col,
                    "message": f"Negative values: {neg_count} rows",
                })

    conn.close()

    return {
        "table": table_name,
        "exists": True,
        "total_rows": total,
        "columns": len(columns),
        "issues": issues,
        "issue_count": len(issues),
        "error_count": sum(1 for i in issues if i["type"] == "error"),
        "warning_count": sum(1 for i in issues if i["type"] == "warning"),
    }


def validate_all_tables() -> dict[str, Any]:
    """Validate all tables in the database."""
    from .db import DB_PATH

    conn = sqlite3.connect(str(DB_PATH))
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    conn.close()

    results = []
    total_issues = 0
    total_errors = 0

    for table in tables:
        result = validate_table(table)
        results.append(result)
        total_issues += result["issue_count"]
        total_errors += result["error_count"]

    return {
        "tables": len(tables),
        "results": results,
        "total_issues": total_issues,
        "total_errors": total_errors,
        "status": "healthy" if total_errors == 0 else "degraded",
    }


def get_quality_summary() -> dict[str, Any]:
    """Get a summary of data quality across all tables."""
    validation = validate_all_tables()

    return {
        "status": validation["status"],
        "tables_checked": validation["tables"],
        "total_issues": validation["total_issues"],
        "total_errors": validation["total_errors"],
        "top_issues": sorted(
            [i for r in validation["results"] for i in r["issues"]],
            key=lambda x: {"error": 0, "warning": 1, "info": 2}.get(x["type"], 3)
        )[:10],
    }
