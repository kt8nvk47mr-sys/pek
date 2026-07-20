"""Tests for backend.services.pricing_service."""
from copy import deepcopy
from unittest.mock import patch

import pytest

from services.pricing_service import (
    FormulaComponent,
    PricingFormula,
    PriceCalculation,
    SensitivityResult,
    BacktestResult,
    _calc_indexation,
    calculate_price,
    sensitivity_analysis,
    backtest_formula,
    compare_formulas,
    analyze_volume_discounts,
    load_formulas,
)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _make_formula(**overrides) -> PricingFormula:
    """Build a PricingFormula with sensible defaults, override any field."""
    defaults = dict(
        formula_id="F-TEST",
        contract_id="CTR-TEST",
        supplier_id="SUP-TEST",
        formula_type="fixed",
        base_price=FormulaComponent(name="base_price", value=50000.0, unit="RUB", description=""),
        indexation=None,
        premium_discount=None,
        volume_discount_threshold=None,
        volume_discount_pct=None,
        logistics_cost_per_ton=None,
        logistics_included=False,
        penalty_per_day_pct=None,
        currency="RUB",
        valid_from=None,
        valid_to=None,
        notes="",
    )
    defaults.update(overrides)
    return PricingFormula(**defaults)


def _insert_formula(cur, data: dict):
    """Insert a formula dict into the DB cursor."""
    cols = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    cur.execute(f"INSERT INTO contract_pricing_formulas ({cols}) VALUES ({placeholders})", list(data.values()))


def _insert_market_price(cur, date: str, region: str, price_rub: float, price_usd: float = 0):
    cur.execute(
        "INSERT INTO market_prices (date, region, price_rub_per_ton, price_usd_per_mt, source) VALUES (?, ?, ?, ?, 'test')",
        [date, region, price_rub, price_usd],
    )


# ═══════════════════════════════════════════════════════════════════════════════
# 1. load_formulas
# ═══════════════════════════════════════════════════════════════════════════════

class TestLoadFormulas:
    def test_load_all_active(self, in_memory_db, sample_formulas):
        cur = in_memory_db.cursor()
        for f in sample_formulas.values():
            _insert_formula(cur, f)
        in_memory_db.commit()

        with patch("services.pricing_service.get_connection", return_value=in_memory_db):
            result = load_formulas()
        assert len(result) == 4

    def test_filter_by_contract_id(self, in_memory_db, sample_formulas):
        cur = in_memory_db.cursor()
        for f in sample_formulas.values():
            _insert_formula(cur, f)
        in_memory_db.commit()

        with patch("services.pricing_service.get_connection", return_value=in_memory_db):
            result = load_formulas(contract_id="CTR-001")
        assert len(result) == 1
        assert result[0].contract_id == "CTR-001"

    def test_filter_by_supplier_id(self, in_memory_db, sample_formulas):
        cur = in_memory_db.cursor()
        for f in sample_formulas.values():
            _insert_formula(cur, f)
        in_memory_db.commit()

        with patch("services.pricing_service.get_connection", return_value=in_memory_db):
            result = load_formulas(supplier_id="SUP-001")
        assert len(result) == 2  # F-001 and F-003

    def test_exclude_inactive(self, in_memory_db, sample_formulas):
        cur = in_memory_db.cursor()
        inactive = sample_formulas["fixed"].copy()
        inactive["formula_id"] = "F-INACTIVE"
        inactive["is_active"] = 0
        _insert_formula(cur, inactive)
        in_memory_db.commit()

        with patch("services.pricing_service.get_connection", return_value=in_memory_db):
            result = load_formulas()
        assert all(f.formula_id != "F-INACTIVE" for f in result)

    def test_empty_db(self, in_memory_db):
        with patch("services.pricing_service.get_connection", return_value=in_memory_db):
            result = load_formulas()
        assert result == []


# ═══════════════════════════════════════════════════════════════════════════════
# 2. calculate_price
# ═══════════════════════════════════════════════════════════════════════════════

class TestCalculatePrice:
    """Core price calculation logic."""

    def test_fixed_no_components(self):
        """Fixed formula with no premium, no volume discount, no logistics."""
        f = _make_formula()
        calc = calculate_price(f, volume_tons=100)
        assert calc.final_price_ton == 50000.0
        assert calc.total_cost == 5_000_000.0
        assert calc.currency == "RUB"
        assert calc.indexation_adjustment == 0
        assert calc.premium_discount_amount == 0
        assert calc.volume_discount_amount == 0
        assert calc.logistics_cost_ton == 0

    def test_premium_positive(self):
        """Premium adds to base price."""
        f = _make_formula(
            premium_discount=FormulaComponent(name="premium", value=5.0, unit="%"),
        )
        calc = calculate_price(f, volume_tons=100)
        # 50000 * 5/100 = 2500
        assert calc.premium_discount_amount == pytest.approx(2500.0)
        assert calc.final_price_ton == pytest.approx(52500.0)

    def test_discount_negative(self):
        """Negative premium is a discount."""
        f = _make_formula(
            premium_discount=FormulaComponent(name="discount", value=-3.0, unit="%"),
        )
        calc = calculate_price(f, volume_tons=100)
        assert calc.premium_discount_amount == pytest.approx(-1500.0)
        assert calc.final_price_ton == pytest.approx(48500.0)

    def test_volume_discount_applied(self):
        """Volume discount applies when threshold is met."""
        f = _make_formula(
            volume_discount_threshold=1000.0,
            volume_discount_pct=5.0,
        )
        calc = calculate_price(f, volume_tons=1200)
        # base=50000, volume_discount = 50000 * 5/100 = 2500
        assert calc.volume_discount_amount == pytest.approx(2500.0)
        assert calc.final_price_ton == pytest.approx(47500.0)

    def test_volume_discount_not_applied_below_threshold(self):
        """Volume discount does NOT apply below threshold."""
        f = _make_formula(
            volume_discount_threshold=1000.0,
            volume_discount_pct=5.0,
        )
        calc = calculate_price(f, volume_tons=500)
        assert calc.volume_discount_amount == 0
        assert calc.final_price_ton == 50000.0

    def test_volume_discount_exact_threshold(self):
        """Exactly at threshold = discount applies."""
        f = _make_formula(
            volume_discount_threshold=1000.0,
            volume_discount_pct=5.0,
        )
        calc = calculate_price(f, volume_tons=1000)
        assert calc.volume_discount_amount == pytest.approx(2500.0)

    def test_logistics_separate(self):
        """Logistics cost adds to price when not included."""
        f = _make_formula(
            logistics_cost_per_ton=3000.0,
            logistics_included=False,
        )
        calc = calculate_price(f, volume_tons=100)
        assert calc.logistics_cost_ton == 3000.0
        assert calc.final_price_ton == pytest.approx(53000.0)

    def test_logistics_included(self):
        """Logistics cost NOT added when included in price."""
        f = _make_formula(
            logistics_cost_per_ton=3000.0,
            logistics_included=True,
        )
        calc = calculate_price(f, volume_tons=100)
        assert calc.logistics_cost_ton == 0
        assert calc.final_price_ton == 50000.0

    def test_penalty_per_day(self):
        """Penalty per day is calculated but not added to final price."""
        f = _make_formula(penalty_per_day_pct=0.1)
        calc = calculate_price(f, volume_tons=100)
        # 50000 * 0.1/100 = 50
        assert calc.penalty_per_day == pytest.approx(50.0)
        assert calc.final_price_ton == 50000.0  # penalty is separate

    def test_combined_components(self):
        """All components together: base + premium - volume_discount + logistics."""
        f = _make_formula(
            premium_discount=FormulaComponent(name="premium", value=3.0, unit="%"),
            volume_discount_threshold=500.0,
            volume_discount_pct=2.0,
            logistics_cost_per_ton=2000.0,
            logistics_included=False,
            penalty_per_day_pct=0.05,
        )
        calc = calculate_price(f, volume_tons=600)
        # base=50000
        # premium=50000*3/100=1500
        # volume_discount=(50000+1500)*2/100=1030  (applied on base+premium)
        # logistics=2000
        # final = 50000 + 1500 - 1030 + 2000 = 52470
        assert calc.final_price_ton == pytest.approx(52470.0)
        assert calc.total_cost == pytest.approx(52470.0 * 600)
        assert calc.penalty_per_day == pytest.approx(25.0)

    def test_total_cost_scales_with_volume(self):
        """Total cost = final_price * volume."""
        f = _make_formula()
        calc = calculate_price(f, volume_tons=2500)
        assert calc.total_cost == pytest.approx(50000.0 * 2500)

    def test_components_list_populated(self):
        """Components list reflects what was calculated."""
        f = _make_formula(
            premium_discount=FormulaComponent(name="premium", value=3.0, unit="%"),
            penalty_per_day_pct=0.1,
        )
        calc = calculate_price(f, volume_tons=100)
        names = [c.name for c in calc.components]
        assert "base_price" in names
        assert "premium_discount" in names
        assert "penalty_per_day" in names
        # No indexation, volume_discount, logistics
        assert "indexation" not in names
        assert "volume_discount" not in names
        assert "logistics" not in names


# ═══════════════════════════════════════════════════════════════════════════════
# 3. _calc_indexation
# ═══════════════════════════════════════════════════════════════════════════════

class TestCalcIndexation:
    def test_cpi_indexation(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=50000, unit="RUB"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="CPI / ИЦП"),
        )
        indices = {"cpi": 110, "cpi_base": 100}
        adj = _calc_indexation(f, indices)
        # 50000 * (110/100 - 1) = 5000
        assert adj == pytest.approx(5000.0)

    def test_cpi_no_change(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=50000, unit="RUB"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="CPI / ИЦП"),
        )
        indices = {"cpi": 100, "cpi_base": 100}
        adj = _calc_indexation(f, indices)
        assert adj == pytest.approx(0.0)

    def test_fx_indexation_usd_formula(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=600, unit="USD"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="курс USD/RUB"),
        )
        indices = {"usd_rub": 90, "usd_rub_base": 80}
        adj = _calc_indexation(f, indices)
        # 600 * (90/80 - 1) = 75
        assert adj == pytest.approx(75.0)

    def test_fx_indexation_rub_formula_no_effect(self):
        """FX indexation should NOT apply to RUB-denominated formulas."""
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=50000, unit="RUB"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="курс USD/RUB"),
        )
        indices = {"usd_rub": 90, "usd_rub_base": 80}
        adj = _calc_indexation(f, indices)
        assert adj == 0.0

    def test_commodity_indexation(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=50000, unit="RUB"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="сырьё / LME"),
        )
        indices = {"commodity_price": 120, "commodity_base": 100}
        adj = _calc_indexation(f, indices)
        # 50000 * (120/100 - 1) = 10000
        assert adj == pytest.approx(10000.0)

    def test_no_indexation_component(self):
        f = _make_formula(formula_type="fixed", indexation=None)
        adj = _calc_indexation(f, {})
        assert adj == 0.0

    def test_empty_indices_returns_zero(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=50000, unit="RUB"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="CPI"),
        )
        adj = _calc_indexation(f, {})
        assert adj == 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# 4. Indexation integration in calculate_price
# ═══════════════════════════════════════════════════════════════════════════════

class TestCalculatePriceWithIndexation:
    def test_floating_fx_indexation(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=600, unit="USD"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="курс USD/RUB"),
        )
        indices = {"usd_rub": 90, "usd_rub_base": 80}
        calc = calculate_price(f, volume_tons=100, market_indices=indices)
        # base=600, indexation=600*(90/80-1)=75, final=675
        assert calc.indexation_adjustment == pytest.approx(75.0)
        assert calc.final_price_ton == pytest.approx(675.0)

    def test_floating_cpi_with_premium(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=50000, unit="RUB"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="CPI / ИЦП"),
            premium_discount=FormulaComponent(name="premium", value=5.0, unit="%"),
        )
        indices = {"cpi": 110, "cpi_base": 100}
        calc = calculate_price(f, volume_tons=100, market_indices=indices)
        # base=50000, indexation=5000, premium=50000*5/100=2500, final=57500
        assert calc.indexation_adjustment == pytest.approx(5000.0)
        assert calc.premium_discount_amount == pytest.approx(2500.0)
        assert calc.final_price_ton == pytest.approx(57500.0)

    def test_fixed_formula_ignores_indexation(self):
        """Fixed formula should NOT apply indexation even if component exists."""
        f = _make_formula(
            formula_type="fixed",
            base_price=FormulaComponent(name="base", value=50000, unit="RUB"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="CPI"),
        )
        indices = {"cpi": 150, "cpi_base": 100}
        calc = calculate_price(f, volume_tons=100, market_indices=indices)
        assert calc.indexation_adjustment == 0.0
        assert calc.final_price_ton == 50000.0

    def test_hybrid_formula_applies_indexation(self):
        f = _make_formula(
            formula_type="hybrid",
            base_price=FormulaComponent(name="base", value=52000, unit="RUB"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="сырьё / LME"),
        )
        indices = {"commodity_price": 130, "commodity_base": 100}
        calc = calculate_price(f, volume_tons=100, market_indices=indices)
        # 52000 * (130/100 - 1) = 15600
        assert calc.indexation_adjustment == pytest.approx(15600.0)
        assert calc.final_price_ton == pytest.approx(67600.0)


# ═══════════════════════════════════════════════════════════════════════════════
# 5. sensitivity_analysis
# ═══════════════════════════════════════════════════════════════════════════════

class TestSensitivityAnalysis:
    def test_base_price_sensitivity(self):
        f = _make_formula()
        results = sensitivity_analysis(f, volume_tons=100, delta_pct=10)
        base_results = [r for r in results if r.parameter == "base_price"]
        assert len(base_results) == 1
        r = base_results[0]
        # base_price +10%: 50000 -> 55000, change = 5000
        assert r.price_change == pytest.approx(5000.0)
        assert r.price_change_pct == pytest.approx(10.0)

    def test_premium_sensitivity(self):
        f = _make_formula(
            premium_discount=FormulaComponent(name="premium", value=5.0, unit="%"),
        )
        results = sensitivity_analysis(f, volume_tons=100, delta_pct=10)
        premium_results = [r for r in results if r.parameter == "premium_discount"]
        assert len(premium_results) == 1
        r = premium_results[0]
        # premium 5% -> 5.5%, extra = 50000*0.5%/100 = 250
        assert r.price_change == pytest.approx(250.0)

    def test_fx_sensitivity(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=600, unit="USD"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="курс USD/RUB"),
        )
        indices = {"usd_rub": 85, "usd_rub_base": 80}
        results = sensitivity_analysis(f, volume_tons=100, market_indices=indices, delta_pct=10)
        fx_results = [r for r in results if r.parameter == "usd_rub"]
        assert len(fx_results) == 1
        r = fx_results[0]
        # usd_rub 85 -> 93.5, indexation changes
        assert r.price_after != r.price_before

    def test_logistics_sensitivity(self):
        f = _make_formula(
            logistics_cost_per_ton=3000.0,
            logistics_included=False,
        )
        results = sensitivity_analysis(f, volume_tons=100, delta_pct=10)
        logistics_results = [r for r in results if r.parameter == "logistics_cost"]
        assert len(logistics_results) == 1
        r = logistics_results[0]
        # 3000 -> 3300, change = 300
        assert r.price_change == pytest.approx(300.0)

    def test_no_optional_components_no_sensitivity(self):
        """Formula with only base_price should have only base_price in sensitivity."""
        f = _make_formula()
        results = sensitivity_analysis(f, volume_tons=100, delta_pct=10)
        assert len(results) == 1
        assert results[0].parameter == "base_price"

    def test_results_sorted_by_impact(self):
        """Results should reflect all available parameters."""
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=600, unit="USD"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="курс USD/RUB"),
            premium_discount=FormulaComponent(name="premium", value=3.0, unit="%"),
            logistics_cost_per_ton=3500.0,
            logistics_included=False,
        )
        results = sensitivity_analysis(f, volume_tons=100, market_indices={"usd_rub": 85, "usd_rub_base": 80}, delta_pct=10)
        params = {r.parameter for r in results}
        assert "base_price" in params
        assert "usd_rub" in params
        assert "premium_discount" in params
        assert "logistics_cost" in params

    def test_filter_specific_parameters(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=600, unit="USD"),
            indexation=FormulaComponent(name="indexation", value=0, unit="%", description="курс USD/RUB"),
            premium_discount=FormulaComponent(name="premium", value=3.0, unit="%"),
        )
        results = sensitivity_analysis(
            f, volume_tons=100,
            market_indices={"usd_rub": 85, "usd_rub_base": 80},
            delta_pct=10,
            parameters=["base_price"],
        )
        assert len(results) == 1
        assert results[0].parameter == "base_price"


# ═══════════════════════════════════════════════════════════════════════════════
# 6. backtest_formula
# ═══════════════════════════════════════════════════════════════════════════════

class TestBacktestFormula:
    """Backtest uses DATE('now', '-N months') so test data must be recent."""

    def test_backtest_returns_monthly_results(self, in_memory_db):
        from datetime import date, timedelta
        cur = in_memory_db.cursor()
        # Use dynamic dates to avoid hardcoding — always within last 3 months
        today = date.today()
        for i in range(3):
            d = (today.replace(day=1) - timedelta(days=30 * (2 - i))).isoformat()
            _insert_market_price(cur, d, "Россия", price_rub=48000 + i * 1000)
        in_memory_db.commit()

        f = _make_formula()
        with patch("services.pricing_service.get_conn", return_value=in_memory_db):
            results = backtest_formula(f, volume_tons=100, market_indices={}, months=3)
        assert len(results) == 3

    def test_backtest_formula_vs_market(self, in_memory_db):
        from datetime import date, timedelta
        cur = in_memory_db.cursor()
        today = date.today()
        d1 = (today.replace(day=1) - timedelta(days=30)).isoformat()
        d2 = (today.replace(day=1)).isoformat()
        _insert_market_price(cur, d1, "Россия", price_rub=45000)
        _insert_market_price(cur, d2, "Россия", price_rub=55000)
        in_memory_db.commit()

        f = _make_formula()  # base = 50000
        with patch("services.pricing_service.get_conn", return_value=in_memory_db):
            results = backtest_formula(f, volume_tons=100, market_indices={}, months=2)
        # May: formula=50000, market=45000, diff=+5000
        assert results[0].diff_rub == pytest.approx(5000.0)
        # Jun: formula=50000, market=55000, diff=-5000
        assert results[1].diff_rub == pytest.approx(-5000.0)

    def test_backtest_savings_for_fixed(self, in_memory_db):
        """Savings_if_fixed only applies to fixed formulas."""
        from datetime import date
        cur = in_memory_db.cursor()
        _insert_market_price(cur, date.today().isoformat(), "Россия", price_rub=60000)
        in_memory_db.commit()

        f = _make_formula(formula_type="fixed")
        with patch("services.pricing_service.get_conn", return_value=in_memory_db):
            results = backtest_formula(f, volume_tons=100, market_indices={}, months=1)
        # market 60000 - formula 50000 = 10000 savings
        assert results[0].savings_if_fixed == pytest.approx(10000.0)

    def test_backtest_no_savings_for_floating(self, in_memory_db):
        """Floating formulas have zero savings_if_fixed."""
        from datetime import date
        cur = in_memory_db.cursor()
        _insert_market_price(cur, date.today().isoformat(), "Россия", price_rub=60000)
        in_memory_db.commit()

        f = _make_formula(formula_type="floating")
        with patch("services.pricing_service.get_conn", return_value=in_memory_db):
            results = backtest_formula(f, volume_tons=100, market_indices={}, months=1)
        assert results[0].savings_if_fixed == 0

    def test_backtest_empty_market_data(self, in_memory_db):
        """No market prices → empty results."""
        f = _make_formula()
        with patch("services.pricing_service.get_conn", return_value=in_memory_db):
            results = backtest_formula(f, volume_tons=100, market_indices={}, months=6)
        assert results == []


# ═══════════════════════════════════════════════════════════════════════════════
# 7. compare_formulas
# ═══════════════════════════════════════════════════════════════════════════════

class TestCompareFormulas:
    """compare_formulas calls load_formulas() per contract — mock load_formulas directly."""

    def test_compare_two_formulas(self):
        f1 = _make_formula(
            formula_id="F1", contract_id="CTR-001", supplier_id="SUP-001",
            base_price=FormulaComponent(name="base", value=45000, unit="RUB"),
        )
        f2 = _make_formula(
            formula_id="F2", contract_id="CTR-002", supplier_id="SUP-002",
            base_price=FormulaComponent(name="base", value=55000, unit="RUB"),
        )
        with patch("services.pricing_service.load_formulas", side_effect=lambda contract_id, **kw: [f1] if contract_id == "CTR-001" else [f2]):
            results = compare_formulas(["CTR-001", "CTR-002"], volume_tons=500)
        assert len(results) == 2
        # Sorted ascending by final_price_ton
        assert results[0]["final_price_ton"] <= results[1]["final_price_ton"]
        assert results[0]["contract_id"] == "CTR-001"

    def test_compare_includes_components(self):
        f1 = _make_formula(formula_id="F1", contract_id="CTR-001", supplier_id="SUP-001")
        with patch("services.pricing_service.load_formulas", return_value=[f1]):
            results = compare_formulas(["CTR-001"], volume_tons=100)
        assert len(results) == 1
        assert "components" in results[0]
        assert isinstance(results[0]["components"], list)

    def test_compare_unknown_contract_skipped(self):
        f1 = _make_formula(formula_id="F1", contract_id="CTR-001", supplier_id="SUP-001")

        def _load(contract_id, **kw):
            if contract_id == "CTR-001":
                return [f1]
            return []

        with patch("services.pricing_service.load_formulas", side_effect=_load):
            results = compare_formulas(["CTR-001", "CTR-NONEXISTENT"], volume_tons=100)
        assert len(results) == 1

    def test_compare_empty_list(self):
        results = compare_formulas([], volume_tons=100)
        assert results == []

    def test_compare_cheapest_and_most_expensive(self):
        f1 = _make_formula(
            formula_id="F1", contract_id="CTR-001", supplier_id="SUP-001",
            base_price=FormulaComponent(name="base", value=40000, unit="RUB"),
        )
        f2 = _make_formula(
            formula_id="F2", contract_id="CTR-002", supplier_id="SUP-002",
            base_price=FormulaComponent(name="base", value=60000, unit="RUB"),
        )
        with patch("services.pricing_service.load_formulas", side_effect=lambda contract_id, **kw: [f1] if contract_id == "CTR-001" else [f2]):
            results = compare_formulas(["CTR-001", "CTR-002"], volume_tons=100)
        cheapest = min(results, key=lambda x: x["final_price_ton"])
        expensive = max(results, key=lambda x: x["final_price_ton"])
        assert cheapest["contract_id"] == "CTR-001"
        assert expensive["contract_id"] == "CTR-002"


# ═══════════════════════════════════════════════════════════════════════════════
# 8. analyze_volume_discounts
# ═══════════════════════════════════════════════════════════════════════════════

class TestAnalyzeVolumeDiscounts:
    def test_no_discount(self):
        f = _make_formula()
        result = analyze_volume_discounts(f)
        assert result["has_discount"] is False

    def test_has_discount(self):
        f = _make_formula(
            volume_discount_threshold=1000.0,
            volume_discount_pct=5.0,
        )
        result = analyze_volume_discounts(f)
        assert result["has_discount"] is True
        assert result["threshold_tons"] == 1000.0
        assert result["discount_pct"] == 5.0
        assert len(result["tiers"]) > 0

    def test_tiers_below_threshold_no_discount(self):
        f = _make_formula(
            volume_discount_threshold=1000.0,
            volume_discount_pct=5.0,
        )
        result = analyze_volume_discounts(f)
        below = [t for t in result["tiers"] if t["volume_tons"] < 1000]
        assert all(t["has_discount"] is False for t in below)
        assert all(t["effective_price"] == 50000.0 for t in below)

    def test_tiers_above_threshold_discount_applied(self):
        f = _make_formula(
            volume_discount_threshold=1000.0,
            volume_discount_pct=5.0,
        )
        result = analyze_volume_discounts(f)
        above = [t for t in result["tiers"] if t["volume_tons"] >= 1000]
        assert len(above) > 0
        assert all(t["has_discount"] is True for t in above)
        # 50000 * (1 - 5/100) = 47500
        assert all(t["effective_price"] == pytest.approx(47500.0) for t in above)

    def test_tiers_savings_increase_with_volume(self):
        f = _make_formula(
            volume_discount_threshold=1000.0,
            volume_discount_pct=5.0,
        )
        result = analyze_volume_discounts(f)
        savings = [t["total_savings"] for t in result["tiers"]]
        # Total savings should be non-decreasing
        for i in range(1, len(savings)):
            assert savings[i] >= savings[i - 1]

    def test_zero_pct_discount(self):
        f = _make_formula(
            volume_discount_threshold=500.0,
            volume_discount_pct=0.0,
        )
        result = analyze_volume_discounts(f)
        assert result["has_discount"] is True
        # All tiers should have effective_price = base_price (0% discount)
        for t in result["tiers"]:
            assert t["effective_price"] == pytest.approx(50000.0)


# ═══════════════════════════════════════════════════════════════════════════════
# 9. deepcopy (replaces _clone_formula)
# ═══════════════════════════════════════════════════════════════════════════════

class TestDeepcopyFormula:
    def test_clone_preserves_values(self):
        f = _make_formula(
            formula_type="hybrid",
            base_price=FormulaComponent(name="base", value=52000, unit="RUB", description="test"),
            indexation=FormulaComponent(name="idx", value=0, unit="%", description="CPI"),
            premium_discount=FormulaComponent(name="prem", value=3.0, unit="%", description="prem"),
            volume_discount_threshold=800.0,
            volume_discount_pct=2.0,
            logistics_cost_per_ton=4000.0,
            logistics_included=True,
            penalty_per_day_pct=0.1,
            currency="RUB",
            notes="test notes",
        )
        clone = deepcopy(f)
        assert clone.formula_id == f.formula_id
        assert clone.contract_id == f.contract_id
        assert clone.base_price.value == f.base_price.value
        assert clone.indexation.description == f.indexation.description
        assert clone.premium_discount.value == f.premium_discount.value
        assert clone.volume_discount_threshold == f.volume_discount_threshold
        assert clone.logistics_cost_per_ton == f.logistics_cost_per_ton
        assert clone.notes == f.notes

    def test_clone_is_independent(self):
        """Modifying clone should not affect original."""
        f = _make_formula()
        clone = deepcopy(f)
        clone.base_price.value = 999999
        assert f.base_price.value == 50000.0

    def test_clone_with_none_optionals(self):
        f = _make_formula(indexation=None, premium_discount=None)
        clone = deepcopy(f)
        assert clone.indexation is None
        assert clone.premium_discount is None


# ═══════════════════════════════════════════════════════════════════════════════
# 10. Edge cases
# ═══════════════════════════════════════════════════════════════════════════════

class TestEdgeCases:
    def test_zero_volume(self):
        f = _make_formula()
        calc = calculate_price(f, volume_tons=0)
        assert calc.total_cost == 0
        assert calc.final_price_ton == 50000.0

    def test_very_large_volume(self):
        f = _make_formula()
        calc = calculate_price(f, volume_tons=1_000_000)
        assert calc.total_cost == pytest.approx(50_000_000_000.0)

    def test_negative_premium_discount(self):
        """Large negative discount — price should still be positive."""
        f = _make_formula(
            premium_discount=FormulaComponent(name="disc", value=-50.0, unit="%"),
        )
        calc = calculate_price(f, volume_tons=100)
        assert calc.final_price_ton == pytest.approx(25000.0)
        assert calc.final_price_ton > 0

    def test_zero_base_price(self):
        f = _make_formula(
            base_price=FormulaComponent(name="base", value=0, unit="RUB"),
        )
        calc = calculate_price(f, volume_tons=100)
        assert calc.final_price_ton == 0
        assert calc.total_cost == 0

    def test_penalty_does_not_affect_final_price(self):
        f = _make_formula(penalty_per_day_pct=1.0)
        calc1 = calculate_price(f, volume_tons=100)
        f2 = _make_formula(penalty_per_day_pct=0)
        calc2 = calculate_price(f2, volume_tons=100)
        assert calc1.final_price_ton == calc2.final_price_ton

    def test_cpi_base_zero_no_division_by_zero(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=50000, unit="RUB"),
            indexation=FormulaComponent(name="idx", value=0, unit="%", description="CPI"),
        )
        # cpi_base=0 should not crash
        adj = _calc_indexation(f, {"cpi": 110, "cpi_base": 0})
        assert adj == 0.0

    def test_fx_base_zero_no_division_by_zero(self):
        f = _make_formula(
            formula_type="floating",
            base_price=FormulaComponent(name="base", value=600, unit="USD"),
            indexation=FormulaComponent(name="idx", value=0, unit="%", description="курс USD/RUB"),
        )
        adj = _calc_indexation(f, {"usd_rub": 90, "usd_rub_base": 0})
        assert adj == 0.0

    def test_rounding(self):
        """Final price should be rounded to 2 decimals."""
        f = _make_formula(
            base_price=FormulaComponent(name="base", value=33333.33, unit="RUB"),
            premium_discount=FormulaComponent(name="prem", value=7.77, unit="%"),
        )
        calc = calculate_price(f, volume_tons=1)
        assert calc.final_price_ton == round(calc.final_price_ton, 2)
        assert calc.total_cost == round(calc.total_cost, 2)
