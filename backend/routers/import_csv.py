"""CSV import router."""
from fastapi import APIRouter, Depends, UploadFile, File, Form
from fastapi.responses import JSONResponse

from ..routers.auth import current_user_if_required

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.post("/parse")
async def parse_csv(file: UploadFile = File(...)):
    """Parse CSV file and return structure info."""
    content = await file.read()
    text = content.decode("utf-8")
    from ..services.import_service import parse_csv
    return parse_csv(text)


@router.get("/tables/{table_name}/columns")
def get_table_columns(table_name: str):
    """Get column info for a target table."""
    from ..services.import_service import get_table_columns
    try:
        return {"table": table_name, "columns": get_table_columns(table_name)}
    except ValueError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


@router.post("/map")
async def map_columns(
    file: UploadFile = File(...),
    table_name: str = Form(...),
):
    """Auto-map CSV columns to table columns."""
    content = await file.read()
    text = content.decode("utf-8")
    from ..services.import_service import parse_csv, get_table_columns, map_columns
    try:
        csv_data = parse_csv(text)
        table_columns = get_table_columns(table_name)
    except ValueError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})
    mapping = map_columns(csv_data["columns"], table_columns)
    return {"mapping": mapping, "csv_columns": csv_data["headers"], "table_columns": [c["name"] for c in table_columns]}


@router.post("/import")
async def import_csv(
    file: UploadFile = File(...),
    table_name: str = Form(...),
    mapping_json: str = Form("[]"),
):
    """Import CSV data into a table."""
    import json
    content = await file.read()
    text = content.decode("utf-8")
    mapping = json.loads(mapping_json)
    from ..services.import_service import import_csv as do_import
    try:
        return do_import(table_name, text, mapping)
    except ValueError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})
