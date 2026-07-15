"""FastAPI приложение для GenBI: Снабжение алюминиевого производства."""
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import purchases, quality, suppliers, chat, analytics, inventory, logistics, coke, pricing, export, forecast, alerts, budget

app = FastAPI(
    title="GenBI API",
    description="Generative BI для снабжения алюминиевого производства",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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


@app.get("/")
def root():
    return {"message": "GenBI API — Снабжение алюминиевого производства", "docs": "/docs"}


@app.get("/api/kpi")
def get_kpi():
    from .services.data_service import get_kpi_metrics
    return get_kpi_metrics()


@app.get("/api/schema")
def get_schema():
    from .services.data_service import get_schema_description
    return {"schema": get_schema_description()}
