"""Data validation router."""
from fastapi import APIRouter, Query

router = APIRouter()


@router.get("/summary")
def get_validation_summary():
    """Сводка по качеству данных всех таблиц."""
    from ..services.validation_service import get_quality_summary
    return get_quality_summary()


@router.get("/table/{table_name}")
def validate_table(table_name: str):
    """Валидация конкретной таблицы."""
    from ..services.validation_service import validate_table
    return validate_table(table_name)


@router.get("/all")
def validate_all():
    """Валидация всех таблиц."""
    from ..services.validation_service import validate_all_tables
    return validate_all_tables()
