"""Dashboard endpoints for role-based views."""
from datetime import date, timedelta
from fastapi import APIRouter, Depends
from backend.routers.auth import current_user_if_required
from backend.services.db import get_conn, row_to_dict

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/zakupshchik")
def zakupshchik_dashboard():
    with get_conn() as conn:
        cur = conn.cursor()

        # In transit: logistics records not yet delivered
        cur.execute("""
            SELECT l.purchase_id, l.ship_date, l.current_status, l.eta_date,
                   l.actual_arrival_date, l.transporter, l.transport_number,
                   l.deviation_days, l.deviation_reason,
                   p.supplier_name
            FROM logistics l
            LEFT JOIN purchases p ON l.purchase_id = p.purchase_id
            WHERE l.current_status NOT IN ('delivered', 'Доставлено', 'arrived')
            ORDER BY l.eta_date
        """)
        in_transit = [row_to_dict(cur, r) for r in cur.fetchall()]

        # Overdue: deviation > 0
        cur.execute("""
            SELECT l.purchase_id, l.ship_date, l.current_status, l.eta_date,
                   l.actual_arrival_date, l.transporter, l.transport_number,
                   l.deviation_days, l.deviation_reason,
                   p.supplier_name
            FROM logistics l
            LEFT JOIN purchases p ON l.purchase_id = p.purchase_id
            WHERE l.deviation_days > 0
            ORDER BY l.deviation_days DESC
        """)
        overdue = [row_to_dict(cur, r) for r in cur.fetchall()]

        # Inventory
        cur.execute("""
            SELECT date, plant, warehouse, material_type, material_grade,
                   volume_tons, min_safety_stock_tons, max_capacity_tons, days_of_stock
            FROM inventory
            ORDER BY plant, warehouse
        """)
        inventory = [row_to_dict(cur, r) for r in cur.fetchall()]

    return {"in_transit": in_transit, "overdue": overdue, "inventory": inventory}


@router.get("/analitik")
def analitik_dashboard():
    with get_conn() as conn:
        cur = conn.cursor()

        # Price trends from market_prices
        cur.execute("""
            SELECT date, grade AS material_name, price_rub_per_ton AS price_per_ton
            FROM market_prices
            ORDER BY date
        """)
        price_trends = [row_to_dict(cur, r) for r in cur.fetchall()]

        # Supplier comparison
        cur.execute("""
            SELECT p.supplier_name AS name,
                   COUNT(*) AS purchases,
                   ROUND(AVG(p.price_per_ton)) AS avg_price
            FROM purchases p
            GROUP BY p.supplier_name
            ORDER BY purchases DESC
        """)
        supplier_comparison = [row_to_dict(cur, r) for r in cur.fetchall()]

        # Material summary
        cur.execute("""
            SELECT material_category,
                   COUNT(*) AS count,
                   ROUND(SUM(total_cost)) AS total
            FROM purchases
            GROUP BY material_category
            ORDER BY total DESC
        """)
        material_summary = [row_to_dict(cur, r) for r in cur.fetchall()]

    return {
        "price_trends": price_trends,
        "supplier_comparison": supplier_comparison,
        "material_summary": material_summary,
    }


@router.get("/rukovoditel")
def rukovoditel_dashboard():
    with get_conn() as conn:
        cur = conn.cursor()

        # Budget by category
        cur.execute("""
            SELECT category AS material_category,
                   SUM(planned_amount_rub) AS planned,
                   SUM(planned_volume_tons) AS planned_volume
            FROM budget_plan
            GROUP BY category
            ORDER BY planned DESC
        """)
        budget = [row_to_dict(cur, r) for r in cur.fetchall()]

        # Upcoming contracts (ending within 90 days)
        cutoff = (date.today() + timedelta(days=90)).isoformat()
        cur.execute("""
            SELECT c.contract_id, s.name AS supplier_name,
                   c.date_signed, c.date_start, c.date_end,
                   c.volume_tons, c.price_per_ton, c.status
            FROM contracts c
            LEFT JOIN suppliers s ON c.supplier_id = s.supplier_id
            WHERE c.date_end <= ? AND c.status = 'active'
            ORDER BY c.date_end
        """, (cutoff,))
        upcoming_contracts = [row_to_dict(cur, r) for r in cur.fetchall()]

        # Risk summary: suppliers with delays
        cur.execute("""
            SELECT p.supplier_name AS name,
                   COUNT(*) AS delays
            FROM logistics l
            JOIN purchases p ON l.purchase_id = p.purchase_id
            WHERE l.deviation_days > 0
            GROUP BY p.supplier_name
            ORDER BY delays DESC
        """)
        risk_summary = [row_to_dict(cur, r) for r in cur.fetchall()]

    return {
        "budget": budget,
        "upcoming_contracts": upcoming_contracts,
        "risk_summary": risk_summary,
    }


@router.get("/director")
def director_dashboard():
    with get_conn() as conn:
        cur = conn.cursor()

        # Cost breakdown by material grade
        cur.execute("""
            SELECT material_grade, ROUND(SUM(total_cost)) AS total
            FROM purchases
            GROUP BY material_grade
            ORDER BY total DESC
        """)
        cost_breakdown = [row_to_dict(cur, r) for r in cur.fetchall()]

        # Annual trend by month
        cur.execute("""
            SELECT strftime('%Y-%m', date) AS month,
                   ROUND(SUM(total_cost)) AS total
            FROM purchases
            GROUP BY month
            ORDER BY month
        """)
        annual_trend = [row_to_dict(cur, r) for r in cur.fetchall()]

        # ROI: raw material cost vs estimated revenue (markup ~40%)
        cur.execute("SELECT ROUND(SUM(total_cost)) AS raw_material_cost FROM purchases")
        raw = cur.fetchone()
        raw_cost = raw[0] if raw and raw[0] else 0
        revenue = round(raw_cost * 1.4) if raw_cost else 0

        roi = [{"raw_material_cost": raw_cost, "estimated_revenue": revenue}]

    return {
        "cost_breakdown": cost_breakdown,
        "annual_trend": annual_trend,
        "roi": roi,
    }
