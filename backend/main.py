"""FastAPI приложение для GenBI: Снабжение алюминиевого производства."""
import atexit
import logging
import os
import time
import uuid
from collections import defaultdict
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)
logger = logging.getLogger("genbi")

from .routers import purchases, quality, suppliers, chat, analytics, inventory, logistics, coke, pricing, export, forecast, alerts, budget, digest, contracts, reports, validation, import_csv, integrations, negotiations
from .services.db import DB_PATH
from .websocket import event_bus

app = FastAPI(
    title="GenBI API",
    description="Generative BI для снабжения алюминиевого производства",
    version="1.0.0",
)

_cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting: 10 requests per minute per IP for /api/chat
_chat_hits: dict[str, list[float]] = defaultdict(list)
_RATE_LIMIT = 10
_RATE_WINDOW = 60
_last_cleanup: float = 0

# Metrics counters
_metrics = {
    "request_count": 0,
    "error_count": 0,
    "total_latency_ms": 0.0,
    "by_path": defaultdict(lambda: {"count": 0, "errors": 0, "latency_ms": 0.0}),
}


@app.middleware("http")
async def rate_limit_chat(request: Request, call_next):
    global _last_cleanup
    path = request.url.path.rstrip("/")
    if path == "/api/chat" and request.method == "POST":
        ip = request.client.host if request.client else "unknown"
        now = time.time()
        # Periodic full cleanup every 60s: remove stale IPs
        if now - _last_cleanup > 60:
            stale = [k for k, v in _chat_hits.items() if not v or now - v[-1] > _RATE_WINDOW]
            for k in stale:
                del _chat_hits[k]
            _last_cleanup = now
        # Emergency cleanup if dict grows too large
        if len(_chat_hits) > 10000:
            _chat_hits.clear()
        _chat_hits[ip] = [t for t in _chat_hits[ip] if now - t < _RATE_WINDOW]
        if not _chat_hits[ip]:
            del _chat_hits[ip]
        elif len(_chat_hits[ip]) >= _RATE_LIMIT:
            return JSONResponse(status_code=429, content={"error": "Rate limit exceeded. Try again later."})
        _chat_hits.setdefault(ip, []).append(now)
    return await call_next(request)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = uuid.uuid4().hex[:12]
    start = time.time()
    response = await call_next(request)
    elapsed = (time.time() - start) * 1000
    status = response.status_code

    _metrics["request_count"] += 1
    _metrics["total_latency_ms"] += elapsed
    if status >= 500:
        _metrics["error_count"] += 1
    path = request.url.path
    _metrics["by_path"][path]["count"] += 1
    _metrics["by_path"][path]["latency_ms"] += elapsed
    if status >= 500:
        _metrics["by_path"][path]["errors"] += 1

    level = logging.WARNING if status >= 500 else logging.INFO
    logger.log(level, "%s %s %d %.1fms req=%s",
               request.method, request.url.path, status, elapsed, request_id)
    response.headers["X-Request-ID"] = request_id
    return response


@app.on_event("startup")
async def startup_event():
    """Проверка существования БД при старте."""
    if not DB_PATH.exists():
        logger.error(f"Database not found: {DB_PATH}")
        logger.error("Run: python scripts/create_full_db.py")
    else:
        logger.info(f"Database found: {DB_PATH}")


@app.on_event("startup")
def startup_scheduler():
    """Start report scheduler on app startup."""
    from backend.services.report_scheduler import start_scheduler
    start_scheduler()


atexit.register(lambda: __import__('backend.services.report_scheduler', fromlist=['stop_scheduler']).stop_scheduler())


app.include_router(purchases.router, prefix="/api/purchases", tags=["Purchases"])
app.include_router(quality.router, prefix="/api/quality", tags=["Quality"])
app.include_router(suppliers.router, prefix="/api/suppliers", tags=["Suppliers"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(inventory.router, prefix="/api/inventory", tags=["Inventory"])
app.include_router(logistics.router, prefix="/api/logistics", tags=["Logistics"])
app.include_router(coke.router, prefix="/api/coke", tags=["Petroleum Coke"])
app.include_router(pricing.router, prefix="/api/pricing", tags=["Pricing"])
app.include_router(export.router, prefix="/api/export", tags=["Export"])
app.include_router(forecast.router, prefix="/api/forecast", tags=["Forecast"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["Alerts"])
app.include_router(budget.router, prefix="/api/budget", tags=["Budget"])
app.include_router(digest.router, prefix="/api/digest", tags=["Digest"])
app.include_router(contracts.router, prefix="/api/contracts", tags=["Contracts"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
app.include_router(validation.router, prefix="/api/validation", tags=["Data Validation"])
app.include_router(import_csv.router, prefix="/api/import", tags=["CSV Import"])
app.include_router(integrations.router, prefix="/api/integrations", tags=["Integrations"])
app.include_router(negotiations.router, prefix="/api/negotiations", tags=["Negotiations"])


@app.get("/")
def root():
    return {"message": "GenBI API — Снабжение алюминиевого производства", "docs": "/docs"}


@app.get("/api/dashboard/zakupshchik")
def get_zakupshchik_dashboard():
    from .services.data_service import run_query, df_to_records

    in_transit = run_query("""
        SELECT l.*, p.supplier_name
        FROM logistics l
        LEFT JOIN purchases p ON l.purchase_id = p.purchase_id
        WHERE l.current_status = 'in_transit'
        ORDER BY l.eta_date
    """)

    overdue = run_query("""
        SELECT l.*, p.supplier_name
        FROM logistics l
        LEFT JOIN purchases p ON l.purchase_id = p.purchase_id
        WHERE l.deviation_days > 0
        ORDER BY l.deviation_days DESC
        LIMIT 10
    """)

    inventory = run_query("""
        SELECT *
        FROM inventory
        WHERE volume_tons > 0
        ORDER BY volume_tons DESC
    """)

    return {
        "in_transit": df_to_records(in_transit) if in_transit is not None else [],
        "overdue": df_to_records(overdue) if overdue is not None else [],
        "inventory": df_to_records(inventory) if inventory is not None else [],
    }


@app.get("/api/dashboard/rukovoditel")
def get_rukovoditel_dashboard():
    from .services.data_service import run_query, df_to_records

    budget = run_query("""
        SELECT category as material_category,
               SUM(planned_amount_rub) as planned,
               SUM(planned_volume_tons) as planned_volume
        FROM budget_plan
        GROUP BY category
    """)

    upcoming_contracts = run_query("""
        SELECT c.*, s.name as supplier_name
        FROM contracts c
        JOIN suppliers s ON c.supplier_id = s.supplier_id
        WHERE c.date_end BETWEEN date('now') AND date('now', '+90 days')
        ORDER BY c.date_end
    """)

    risk_summary = run_query("""
        SELECT s.name, COUNT(CASE WHEN l.deviation_days > 0 THEN 1 END) as delays
        FROM suppliers s
        LEFT JOIN purchases p ON s.supplier_id = p.supplier_id
        LEFT JOIN logistics l ON p.purchase_id = l.purchase_id
        GROUP BY s.name
        HAVING delays > 0
        ORDER BY delays DESC
    """)

    return {
        "budget": df_to_records(budget) if budget is not None else [],
        "upcoming_contracts": df_to_records(upcoming_contracts) if upcoming_contracts is not None else [],
        "risk_summary": df_to_records(risk_summary) if risk_summary is not None else [],
    }


@app.get("/api/dashboard/director")
def get_director_dashboard():
    from .services.data_service import run_query, df_to_records

    cost_breakdown = run_query("""
        SELECT material_grade, SUM(total_cost) as total
        FROM purchases
        GROUP BY material_grade
        ORDER BY total DESC
    """)

    annual_trend = run_query("""
        SELECT strftime('%Y-%m', date) as month, SUM(total_cost) as total
        FROM purchases
        WHERE date >= date('now', '-12 months')
        GROUP BY month
        ORDER BY month
    """)

    roi = run_query("""
        SELECT
            SUM(p.total_cost) as raw_material_cost,
            pp.aluminum_output_tons * 2500 as estimated_revenue
        FROM purchases p
        CROSS JOIN production_plan pp
        WHERE p.date >= date('now', '-12 months')
        LIMIT 1
    """)

    return {
        "cost_breakdown": df_to_records(cost_breakdown) if cost_breakdown is not None else [],
        "annual_trend": df_to_records(annual_trend) if annual_trend is not None else [],
        "roi": df_to_records(roi) if roi is not None else [],
    }


@app.get("/api/dashboard/analitik")
def get_analitik_dashboard():
    from .services.data_service import run_query, df_to_records

    price_trends = run_query("""
        SELECT date, material_name, price_per_ton
        FROM market_prices
        WHERE date >= date('now', '-12 months')
        ORDER BY date
    """)

    supplier_comparison = run_query("""
        SELECT s.name, COUNT(p.id) as purchases, AVG(p.price_per_ton) as avg_price
        FROM purchases p
        JOIN suppliers s ON p.supplier_id = s.id
        GROUP BY s.name
        ORDER BY avg_price
    """)

    material_summary = run_query("""
        SELECT material_category, COUNT(*) as count, SUM(total_cost) as total
        FROM purchases
        GROUP BY material_category
    """)

    return {
        "price_trends": df_to_records(price_trends) if price_trends is not None else [],
        "supplier_comparison": df_to_records(supplier_comparison) if supplier_comparison is not None else [],
        "material_summary": df_to_records(material_summary) if material_summary is not None else [],
    }


@app.get("/api/kpi")
def get_kpi(
    date_from: str | None = None,
    date_to: str | None = None,
    plant: str | None = None,
):
    from .services.data_service import get_kpi_metrics
    return get_kpi_metrics(date_from=date_from, date_to=date_to, plant=plant)


@app.get("/api/schema")
def get_schema():
    from .services.data_service import get_schema_description
    return {"schema": get_schema_description()}


@app.get("/api/health")
def health_check():
    """Проверка здоровья сервиса: DB + OpenAI."""
    import sqlite3
    from pathlib import Path
    from .services.db import DB_PATH

    checks = {"db": "ok", "openai_key": "ok"}
    status = "healthy"

    # DB check
    try:
        conn = sqlite3.connect(str(DB_PATH), timeout=5)
        conn.execute("SELECT 1")
        conn.close()
    except Exception as e:
        checks["db"] = f"error: {e}"
        status = "degraded"

    # OpenAI key check
    if not os.getenv("OPENAI_API_KEY"):
        checks["openai_key"] = "missing"
        status = "degraded"

    demo_mode = not bool(os.getenv("OPENAI_API_KEY"))
    return {"status": status, "checks": checks, "version": "1.0.0", "demo_mode": demo_mode}


@app.get("/metrics")
def get_metrics():
    """Метрики сервера: request count, latency, error rate."""
    count = _metrics["request_count"]
    avg_latency = _metrics["total_latency_ms"] / count if count else 0
    error_rate = _metrics["error_count"] / count * 100 if count else 0
    return {
        "request_count": count,
        "error_count": _metrics["error_count"],
        "error_rate_pct": round(error_rate, 2),
        "avg_latency_ms": round(avg_latency, 1),
        "total_latency_ms": round(_metrics["total_latency_ms"], 1),
        "websocket_channels": event_bus.channels,
    }


@app.websocket("/ws/{channel}")
async def websocket_endpoint(websocket: WebSocket, channel: str):
    """WebSocket endpoint for real-time updates.

    Channels: kpi, alerts, logistics
    """
    valid_channels = {"kpi", "alerts", "logistics"}
    if channel not in valid_channels:
        await websocket.close(code=4000, reason=f"Invalid channel. Valid: {valid_channels}")
        return

    await websocket.accept()
    event_bus.subscribe(channel, websocket)
    try:
        while True:
            # Keep connection alive; client can send pings
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        event_bus.unsubscribe(channel, websocket)
    except Exception:
        event_bus.unsubscribe(channel, websocket)
