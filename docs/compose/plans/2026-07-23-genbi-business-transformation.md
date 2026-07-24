# GenBI: План улучшений для бизнес-пользователей

> **For agentic workers:** REQUIRED SUB-SKILL: Use compose:subagent (recommended) or compose:execute to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Превратить GenBI из dev-тула в production-систему для 4 ролей бизнес-пользователей с 13 категориями сырья, role-based дашбордами, алертами, интеграциями и модулем "Цифровой двойник" для подготовки к переговорам.

**Architecture:** 3 параллельных потока (Data → UX → Integration) + отдельный модуль Digital Twin (недели 8-10). Data Layer — 13 новых таблиц SQLite + backfill + NL→SQL expansion. UX Layer — role-based dashboards (4 роли) + MaterialSidebar + алерты + экспорт + PWA. Integration Layer — 1C/MES/email + report scheduler + 10 agents. Digital Twin — NLP-пайплайн для анализа стенограмм + виртуальный оппонент.

**Tech Stack:** Python 3.14+, FastAPI, SQLite, OpenAI GPT-4o (NL→SQL + NLP), React 18, TypeScript, Tailwind CSS, Recharts, Vite, Whisper API (STT), openpyxl (Excel), WeasyPrint (PDF)

## Global Constraints

- Python 3.14+, Node.js 18+
- SQLite (без миграций — CREATE TABLE IF NOT EXISTS)
- All SQL: SELECT only, no mutations
- `.env` не коммитить
- `*.db` не коммитить
- Wiki: пишет только wiki-maintainer
- Тесты: pytest для backend, vitest для frontend
- Все существующие 186 тестов должны продолжать работать

---

## Фаза 1: Data Layer (Недели 1-3)

### Task 1.1: Backfill market_prices + расширение suppliers

**Covers:** [S2]

**Files:**
- Create: `scripts/backfill_market_prices.py`
- Modify: `scripts/create_full_db.py` (добавить категорию в suppliers)
- Modify: `backend/services/data_service.py` (добавить `get_material_summary()`)

**Interfaces:**
- Consumes: `data/sample/market_prices.csv` (существующий)
- Produces: `backfill_market_prices()` → заполняет `market_prices` за 2023-2025

- [ ] **Step 1: Write backfill script**

```python
# scripts/backfill_market_prices.py
"""Backfill market_prices with 2+ years of synthetic data for seasonality analysis."""
import sqlite3
import random
from datetime import datetime, timedelta

def backfill(db_path: str = "pitch_bi.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Generate monthly data from 2023-01 to 2025-12
    start = datetime(2023, 1, 1)
    end = datetime(2025, 12, 31)

    materials = [
        ("КУП", 45000, 55000),   # base price range RUB/ton
        ("нефтяной кокс", 38000, 48000),
    ]

    current = start
    while current <= end:
        for material_name, price_min, price_max in materials:
            # Seasonal variation: +10% winter, -5% summer
            month = current.month
            seasonal_factor = 1.1 if month in [11, 12, 1, 2] else 0.95 if month in [6, 7, 8] else 1.0
            base_price = random.uniform(price_min, price_max)
            price = round(base_price * seasonal_factor, 2)

            cursor.execute("""
                INSERT OR IGNORE INTO market_prices (date, material_name, price_per_ton, currency, source)
                VALUES (?, ?, ?, 'RUB', 'backfill_synthetic')
            """, (current.strftime("%Y-%m-%d"), material_name, price))

        current += (current.replace(day=28) + timedelta(days=4)).replace(day=1)

    conn.commit()
    conn.close()
    print(f"Backfilled market_prices from {start.date()} to {end.date()}")

if __name__ == "__main__":
    backfill()
```

- [ ] **Step 2: Run backfill**

Run: `python scripts/backfill_market_prices.py`
Expected: "Backfilled market_prices from 2023-01-01 to 2025-12-31"

- [ ] **Step 3: Add category field to suppliers in create_full_db.py**

```python
# In scripts/create_full_db.py, add to suppliers CREATE TABLE:
# category TEXT DEFAULT 'carbon'  -- carbon/alumina/energy/chemical/refractory/ligature
```

- [ ] **Step 4: Add `get_material_summary()` to data_service.py**

```python
def get_material_summary(material_category: str, date_from: str, date_to: str) -> dict:
    """Get summary stats for a material category."""
    query = """
        SELECT
            material_category,
            COUNT(*) as purchase_count,
            SUM(total_cost) as total_spent,
            AVG(price_per_ton) as avg_price,
            MIN(price_per_ton) as min_price,
            MAX(price_per_ton) as max_price
        FROM purchases
        WHERE material_category = ? AND purchase_date BETWEEN ? AND ?
        GROUP BY material_category
    """
    return run_query(query, params=(material_category, date_from, date_to))
```

- [ ] **Step 5: Commit**

```bash
git add scripts/backfill_market_prices.py scripts/create_full_db.py backend/services/data_service.py
git commit -m "feat(data): backfill market_prices + add material_category support"
```

---

### Task 1.2: CREATE TABLE bauxite, alumina, anodes

**Covers:** [S2]

**Files:**
- Modify: `scripts/create_full_db.py` (добавить 3 новые таблицы)
- Create: `data/sample/bauxite.csv`
- Create: `data/sample/alumina.csv`
- Create: `data/sample/anodes.csv`

**Interfaces:**
- Consumes: ничего (чистые CREATE TABLE)
- Produces: 3 новые таблицы в SQLite

- [ ] **Step 1: Add CREATE TABLE statements to create_full_db.py**

```python
# Add after existing tables:

CREATE_TABLES += """
CREATE TABLE IF NOT EXISTS bauxite (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER,
    deposit TEXT,
    Al2O3_pct REAL,
    SiO2_pct REAL,
    Fe2O3_pct REAL,
    TiO2_pct REAL,
    price_per_ton REAL,
    moisture_pct REAL,
    delivery_date TEXT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS alumina (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER,
    grade TEXT,
    price_per_ton REAL,
    Al2O3_pct REAL,
    Na2O_pct REAL,
    Fe2O3_pct REAL,
    SiO2_pct REAL,
    LOI_pct REAL,
    delivery_date TEXT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS anodes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    anode_type TEXT,
    recipe_id TEXT,
    coke_consumption_tons REAL,
    pitch_consumption_tons REAL,
    baking_cost REAL,
    quality_grade TEXT,
    production_date TEXT
);
"""
```

- [ ] **Step 2: Create sample CSV files**

```csv
# data/sample/bauxite.csv
supplier_id,deposit,Al2O3_pct,SiO2_pct,Fe2O3_pct,TiO2_pct,price_per_ton,moisture_pct,delivery_date
1,Северное месторождение,52.3,8.1,18.5,2.8,3200,12.5,2026-01-15
2,Южное месторождение,48.7,10.2,20.1,3.1,3400,14.2,2026-02-01
3,Восточное месторождение,55.1,6.8,16.3,2.4,3100,11.8,2026-01-20
```

- [ ] **Step 3: Run create_full_db.py**

Run: `python scripts/create_full_db.py`
Expected: Tables created successfully

- [ ] **Step 4: Verify tables exist**

Run: `python -c "import sqlite3; conn=sqlite3.connect('pitch_bi.db'); print([r[0] for r in conn.execute(\"SELECT name FROM sqlite_master WHERE type='table' AND name IN ('bauxite','alumina','anodes')\").fetchall()])"`
Expected: `['alumina', 'anodes', 'bauxite']`

- [ ] **Step 5: Commit**

```bash
git add scripts/create_full_db.py data/sample/bauxite.csv data/sample/alumina.csv data/sample/anodes.csv
git commit -m "feat(data): add bauxite, alumina, anodes tables"
```

---

### Task 1.3: CREATE TABLE oil_products, coal, gas, energy

**Covers:** [S2]

**Files:**
- Modify: `scripts/create_full_db.py`
- Create: `data/sample/oil_products.csv`
- Create: `data/sample/coal.csv`
- Create: `data/sample/gas_contracts.csv`
- Create: `data/sample/energy_contracts.csv`
- Create: `data/sample/energy_consumption.csv`

**Interfaces:**
- Consumes: ничего
- Produces: 5 новых таблиц

- [ ] **Step 1: Add CREATE TABLE statements**

```python
CREATE_TABLES += """
CREATE TABLE IF NOT EXISTS oil_products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_type TEXT,
    supplier_id INTEGER,
    price_per_ton REAL,
    density REAL,
    sulfur_pct REAL,
    flash_point REAL,
    delivery_date TEXT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS coal (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    coal_type TEXT,
    supplier_id INTEGER,
    price_per_ton REAL,
    calorific_value_kcal REAL,
    ash_pct REAL,
    moisture_pct REAL,
    sulfur_pct REAL,
    delivery_date TEXT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS gas_contracts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER,
    tariff_per_m3 REAL,
    volume_m3 REAL,
    heating_value REAL,
    period TEXT,
    pressure_mpa REAL,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS energy_contracts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER,
    tariff_per_mwh REAL,
    peak_offpeak_ratio REAL,
    capacity_mw REAL,
    voltage_class TEXT,
    period TEXT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS energy_consumption (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plant_id INTEGER,
    month TEXT,
    electricity_mwh REAL,
    gas_m3 REAL,
    fuel_tons REAL,
    production_volume REAL,
    intensity_kwh_per_ton REAL
);
"""
```

- [ ] **Step 2: Create sample CSV files (5 файлов)**

- [ ] **Step 3: Run create_full_db.py**

- [ ] **Step 4: Verify all 5 tables exist**

- [ ] **Step 5: Commit**

```bash
git add scripts/create_full_db.py data/sample/oil_products.csv data/sample/coal.csv data/sample/gas_contracts.csv data/sample/energy_contracts.csv data/sample/energy_consumption.csv
git commit -m "feat(data): add oil_products, coal, gas, energy tables"
```

---

### Task 1.4: CREATE TABLE caustic_soda, cryolite, ligature, flux, refractory

**Covers:** [S2]

**Files:**
- Modify: `scripts/create_full_db.py`
- Create: 5 sample CSV files

**Interfaces:**
- Consumes: ничего
- Produces: 5 новых таблиц

- [ ] **Step 1: Add CREATE TABLE statements for 5 remaining tables**

- [ ] **Step 2: Create sample CSV files**

- [ ] **Step 3: Run create_full_db.py**

- [ ] **Step 4: Verify all 13 new tables exist**

- [ ] **Step 5: Commit**

---

### Task 1.5: Expand existing tables (suppliers, purchases, quality, inventory, contracts)

**Covers:** [S2]

**Files:**
- Modify: `scripts/create_full_db.py` (ALTER TABLE для существующих таблиц)
- Modify: `backend/services/data_service.py` (обновить запросы)

**Interfaces:**
- Consumes: существующие таблицы
- Produces: расширенные существующие таблицы

- [ ] **Step 1: Add ALTER TABLE statements**

```python
# After CREATE TABLE, add:
ALTERS = [
    "ALTER TABLE suppliers ADD COLUMN category TEXT DEFAULT 'carbon'",
    "ALTER TABLE purchases ADD COLUMN material_category TEXT DEFAULT 'carbon'",
    "ALTER TABLE purchases ADD COLUMN unit TEXT DEFAULT 'tons'",
    "ALTER TABLE quality ADD COLUMN material_category TEXT DEFAULT 'carbon'",
    "ALTER TABLE inventory ADD COLUMN material_category TEXT DEFAULT 'carbon'",
    "ALTER TABLE inventory ADD COLUMN shelf_life_days INTEGER",
    "ALTER TABLE inventory ADD COLUMN expiration_date TEXT",
    "ALTER TABLE contracts ADD COLUMN material_category TEXT DEFAULT 'carbon'",
    "ALTER TABLE contracts ADD COLUMN pricing_basis TEXT DEFAULT 'fixed'",
]
```

- [ ] **Step 2: Add try/except for ALTER TABLE (idempotent)**

- [ ] **Step 3: Run create_full_db.py**

- [ ] **Step 4: Verify new columns exist**

- [ ] **Step 5: Commit**

---

### Task 1.6: 15 новых few-shot примеров для NL→SQL

**Covers:** [S2]

**Files:**
- Modify: `backend/services/ai_service.py` (добавить few-shot в промпт)

**Interfaces:**
- Consumes: новые таблицы (bauxite, alumina, energy, etc.)
- Produces: расширенный few-shot промпт для GPT-4o

- [ ] **Step 1: Add 15 new few-shot examples**

```python
# In ai_service.py, add to FEW_SHOT_EXAMPLES:
FEW_SHOT_EXAMPLES += [
    {
        "question": "Сколько бокситов закупили за квартал?",
        "sql": "SELECT SUM(volume_tons) as total_bauxite FROM bauxite WHERE delivery_date BETWEEN '2026-01-01' AND '2026-03-31'"
    },
    {
        "question": "Какой глинозём лучше по содержанию Al2O3?",
        "sql": "SELECT supplier_id, grade, Al2O3_pct, price_per_ton FROM alumina ORDER BY Al2O3_pct DESC"
    },
    {
        "question": "Сколько электроэнергии потребовал завод за месяц?",
        "sql": "SELECT plant_id, electricity_mwh, gas_m3, fuel_tons FROM energy_consumption WHERE month = '2026-01'"
    },
    {
        "question": "Себестоимость алюминия: breakdown по компонентам",
        "sql": "SELECT 'бокситы' as component, SUM(price_per_ton) as cost FROM bauxite UNION ALL SELECT 'энергия', SUM(tariff_per_mwh * electricity_mwh) FROM energy_contracts ec JOIN energy_consumption en ON ec.period = en.month"
    },
    # ... 11 more examples for oil, coal, gas, NaOH, cryolite, ligature, flux, refractory, anodes, seasonality, ROI
]
```

- [ ] **Step 2: Test NL→SQL with new examples**

Run: `curl -X POST http://localhost:8000/api/chat -H "Content-Type: application/json" -d '{"question": "Сколько бокситов закупили за квартал?"}'`
Expected: SQL query returned with bauxite data

- [ ] **Step 3: Commit**

---

## Фаза 2: UX Layer (Недели 3-6)

### Task 2.1: Role Selector + Role-Based Routing

**Covers:** [S3]

**Files:**
- Create: `frontend/src/components/RoleSelector.tsx`
- Create: `frontend/src/context/RoleContext.tsx`
- Modify: `frontend/src/App.tsx` (добавить RoleProvider)
- Modify: `frontend/src/components/Layout.tsx` (добавить role selector в хедер)

**Interfaces:**
- Consumes: RoleContext
- Produces: `useRole()` hook, role-based conditional rendering

- [ ] **Step 1: Create RoleContext**

```tsx
// frontend/src/context/RoleContext.tsx
import { createContext, useContext, useState } from 'react';

type Role = 'zakupshchik' | 'analitik' | 'rukovoditel' | 'director';

interface RoleContextType {
  role: Role;
  setRole: (role: Role) => void;
}

const RoleContext = createContext<RoleContextType | null>(null);

export function RoleProvider({ children }: { children: React.ReactNode }) {
  const [role, setRole] = useState<Role>(() => {
    return (localStorage.getItem('genbi_role') as Role) || 'zakupshchik';
  });

  const handleSetRole = (newRole: Role) => {
    setRole(newRole);
    localStorage.setItem('genbi_role', newRole);
  };

  return (
    <RoleContext.Provider value={{ role, setRole: handleSetRole }}>
      {children}
    </RoleContext.Provider>
  );
}

export function useRole() {
  const ctx = useContext(RoleContext);
  if (!ctx) throw new Error('useRole must be used within RoleProvider');
  return ctx;
}

export type { Role };
```

- [ ] **Step 2: Create RoleSelector component**

```tsx
// frontend/src/components/RoleSelector.tsx
import { useRole, Role } from '../context/RoleContext';

const ROLES: { value: Role; label: string }[] = [
  { value: 'zakupshchik', label: 'Закупщик' },
  { value: 'analitik', label: 'Аналитик' },
  { value: 'rukovoditel', label: 'Руководитель' },
  { value: 'director', label: 'Директор' },
];

export default function RoleSelector() {
  const { role, setRole } = useRole();

  return (
    <select
      value={role}
      onChange={(e) => setRole(e.target.value as Role)}
      className="bg-white dark:bg-gray-800 border rounded px-2 py-1 text-sm"
      aria-label="Выбор роли"
    >
      {ROLES.map((r) => (
        <option key={r.value} value={r.value}>{r.label}</option>
      ))}
    </select>
  );
}
```

- [ ] **Step 3: Add RoleProvider to App.tsx**

- [ ] **Step 4: Add RoleSelector to Layout header**

- [ ] **Step 5: Test role switching in browser**

- [ ] **Step 6: Commit**

---

### Task 2.2: MaterialSidebar

**Covers:** [S3]

**Files:**
- Create: `frontend/src/components/MaterialSidebar.tsx`
- Modify: `frontend/src/components/Layout.tsx` (интегрировать сайдбар)

**Interfaces:**
- Consumes: useRole()
- Produces: MaterialSidebar с деревом категорий

- [ ] **Step 1: Create MaterialSidebar**

```tsx
// frontend/src/components/MaterialSidebar.tsx
import { useState } from 'react';

interface MaterialNode {
  id: string;
  label: string;
  children?: MaterialNode[];
}

const MATERIAL_TREE: MaterialNode[] = [
  {
    id: 'chain',
    label: 'Цепочка производства',
    children: [
      { id: 'bauxite', label: 'Бокситы' },
      { id: 'naoh', label: 'Каустическая сода' },
      { id: 'alumina', label: 'Глинозём' },
      { id: 'carbon', label: 'Карбонатное сырьё', children: [
        { id: 'pitch', label: 'Каменноугольный пек' },
        { id: 'coke', label: 'Нефтяной кокс' },
      ]},
      { id: 'anodes', label: 'Аноды' },
      { id: 'energy', label: 'Энергия', children: [
        { id: 'electricity', label: 'Электроэнергия' },
        { id: 'gas', label: 'Газ' },
        { id: 'oil', label: 'Нефть/Дизель' },
        { id: 'coal', label: 'Уголь' },
      ]},
      { id: 'cryolite', label: 'Криолит и фториды' },
      { id: 'ligature', label: 'Лигатура' },
      { id: 'flux', label: 'Флюсы и добавки' },
      { id: 'refractory', label: 'Огнеупоры' },
    ],
  },
];

function TreeNode({ node, depth = 0 }: { node: MaterialNode; depth?: number }) {
  const [expanded, setExpanded] = useState(depth < 1);
  const hasChildren = node.children && node.children.length > 0;

  return (
    <div>
      <button
        onClick={() => hasChildren && setExpanded(!expanded)}
        className="w-full text-left px-2 py-1 hover:bg-gray-100 dark:hover:bg-gray-700 rounded text-sm flex items-center gap-1"
        style={{ paddingLeft: `${depth * 16 + 8}px` }}
      >
        {hasChildren && <span className="text-xs">{expanded ? '▼' : '▶'}</span>}
        {node.label}
      </button>
      {expanded && hasChildren && (
        <div>
          {node.children!.map((child) => (
            <TreeNode key={child.id} node={child} depth={depth + 1} />
          ))}
        </div>
      )}
    </div>
  );
}

export default function MaterialSidebar({ onSelect }: { onSelect: (id: string) => void }) {
  return (
    <nav className="w-56 border-r bg-gray-50 dark:bg-gray-900 p-2 overflow-y-auto" aria-label="Материалы">
      <h3 className="px-2 py-1 text-xs font-semibold text-gray-500 uppercase">Сырьё и материалы</h3>
      {MATERIAL_TREE.map((node) => (
        <div key={node.id} onClick={() => onSelect(node.id)}>
          <TreeNode node={node} />
        </div>
      ))}
    </nav>
  );
}
```

- [ ] **Step 2: Integrate into Layout.tsx**

- [ ] **Step 3: Test sidebar navigation**

- [ ] **Step 4: Commit**

---

### Task 2.3: Role-Based Dashboard — Закупщик

**Covers:** [S3]

**Files:**
- Create: `frontend/src/pages/DashboardZakupshchik.tsx`
- Modify: `frontend/src/pages/Dashboard.tsx` (роутинг по роли)
- Modify: `backend/routers/main.py` (добавить `GET /api/dashboard/zakupshchik`)

**Interfaces:**
- Consumes: `useRole()`, `GET /api/dashboard/zakupshchik`
- Produces: Операционный дашборд

- [ ] **Step 1: Add backend endpoint**

```python
# In backend/routers/main.py
@router.get("/api/dashboard/zakupshchik")
def get_zakupshchik_dashboard():
    """Операционный дашборд для закупщика."""
    from backend.services.data_service import run_query

    # Текущие партии в пути
    in_transit = run_query("""
        SELECT l.*, s.name as supplier_name
        FROM logistics l
        JOIN suppliers s ON l.supplier_id = s.id
        WHERE l.current_status = 'in_transit'
        ORDER BY l.estimated_arrival
    """)

    # Просроченные поставки
    overdue = run_query("""
        SELECT l.*, s.name as supplier_name
        FROM logistics l
        JOIN suppliers s ON l.supplier_id = s.id
        WHERE l.deviation_days > 0
        ORDER BY l.deviation_days DESC
        LIMIT 10
    """)

    # Остатки на складе
    inventory = run_query("""
        SELECT i.*, s.name as supplier_name
        FROM inventory i
        JOIN suppliers s ON i.supplier_id = s.id
        WHERE i.volume_tons > 0
        ORDER BY i.volume_tons DESC
    """)

    return {
        "in_transit": in_transit,
        "overdue": overdue,
        "inventory": inventory,
    }
```

- [ ] **Step 2: Create DashboardZakupshchik.tsx**

- [ ] **Step 3: Add role-based routing in Dashboard.tsx**

- [ ] **Step 4: Test in browser**

- [ ] **Step 5: Commit**

---

### Task 2.4: Role-Based Dashboard — Аналитик

**Covers:** [S3]

**Files:**
- Create: `frontend/src/pages/DashboardAnalitik.tsx`
- Modify: `backend/routers/main.py` (добавить `GET /api/dashboard/analitik`)

**Interfaces:**
- Consumes: `useRole()`, `GET /api/dashboard/analitik`
- Produces: Аналитический дашборд

- [ ] **Step 1: Add backend endpoint with trend data, comparison, sensitivity**

- [ ] **Step 2: Create DashboardAnalitik.tsx with Recharts graphs**

- [ ] **Step 3: Test**

- [ ] **Step 4: Commit**

---

### Task 2.5: Role-Based Dashboard — Руководитель + Директор

**Covers:** [S3]

**Files:**
- Create: `frontend/src/pages/DashboardRukovoditel.tsx`
- Create: `frontend/src/pages/DashboardDirector.tsx`
- Modify: `backend/routers/main.py`

**Interfaces:**
- Consumes: KPI, budget, risk data
- Produces: Тактический + стратегический дашборды

- [ ] **Step 1: Add backend endpoints**

- [ ] **Step 2: Create both dashboard components**

- [ ] **Step 3: Test all 4 roles**

- [ ] **Step 4: Commit**

---

### Task 2.6: Alerter Engine (backend)

**Covers:** [S3]

**Files:**
- Create: `backend/services/alerter_engine.py`
- Create: `backend/routers/alerts.py` (расширить существующий)
- Create: `backend/integrations/email_service.py`

**Interfaces:**
- Consumes: все таблицы данных
- Produces: Алерты (email + в приложении)

- [ ] **Step 1: Create alerter_engine.py**

```python
# backend/services/alerter_engine.py
"""Automated alert engine for procurement monitoring."""
import sqlite3
from datetime import datetime, timedelta

ALERT_RULES = [
    {
        "name": "delivery_overdue",
        "query": "SELECT COUNT(*) FROM logistics WHERE deviation_days > 0",
        "threshold": 1,
        "severity": "high",
        "message": "Есть просроченные поставки",
        "channel": "email+app",
    },
    {
        "name": "low_stock",
        "query": "SELECT COUNT(*) FROM inventory WHERE volume_tons < safety_stock",
        "threshold": 1,
        "severity": "critical",
        "message": "Дефицит на складе",
        "channel": "email+app",
    },
    {
        "name": "quality_fail",
        "query": "SELECT COUNT(*) FROM quality WHERE pass_tu = 0 AND test_date >= date('now', '-7 days')",
        "threshold": 1,
        "severity": "high",
        "message": "Брак за последнюю неделю",
        "channel": "app",
    },
    {
        "name": "contract_expiring",
        "query": "SELECT COUNT(*) FROM contracts WHERE end_date BETWEEN date('now') AND date('now', '+30 days')",
        "threshold": 1,
        "severity": "medium",
        "message": "Контракты истекают в ближайшие 30 дней",
        "channel": "email",
    },
    {
        "name": "budget_overrun",
        "query": "SELECT COUNT(*) FROM budget_plan WHERE spent > planned * 1.1",
        "threshold": 1,
        "severity": "high",
        "message": "Превышение бюджета >10%",
        "channel": "email",
    },
]

def check_alerts(db_path: str = "pitch_bi.db") -> list[dict]:
    """Run all alert rules and return triggered alerts."""
    conn = sqlite3.connect(db_path)
    alerts = []

    for rule in ALERT_RULES:
        try:
            count = conn.execute(rule["query"]).fetchone()[0]
            if count >= rule["threshold"]:
                alerts.append({
                    "rule": rule["name"],
                    "severity": rule["severity"],
                    "message": rule["message"],
                    "count": count,
                    "channel": rule["channel"],
                    "checked_at": datetime.now().isoformat(),
                })
        except Exception as e:
            alerts.append({
                "rule": rule["name"],
                "severity": "error",
                "message": f"Ошибка проверки: {e}",
                "channel": "app",
            })

    conn.close()
    return alerts
```

- [ ] **Step 2: Create email_service.py**

```python
# backend/integrations/email_service.py
"""Email service for alerts and reports."""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

def send_alert_email(to: str, subject: str, body: str) -> bool:
    """Send alert email via SMTP."""
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "")
    smtp_pass = os.getenv("SMTP_PASS", "")

    if not smtp_user:
        print("SMTP not configured — skipping email")
        return False

    msg = MIMEMultipart()
    msg["From"] = smtp_user
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Email failed: {e}")
        return False
```

- [ ] **Step 3: Add `GET /api/alerts/check` endpoint**

- [ ] **Step 4: Write tests for alerter_engine**

- [ ] **Step 5: Commit**

---

### Task 2.7: Export to Excel + PDF

**Covers:** [S3]

**Files:**
- Modify: `backend/export.py` (добавить role-based export)
- Create: `backend/services/report_service.py` (PDF generation)

**Interfaces:**
- Consumes: данные из всех таблиц
- Produces: .xlsx и .pdf файлы

- [ ] **Step 1: Add role-based export templates**

- [ ] **Step 2: Add PDF generation with WeasyPrint**

- [ ] **Step 3: Add `GET /api/export/{role}/pdf` endpoint**

- [ ] **Step 4: Test export**

- [ ] **Step 5: Commit**

---

### Task 2.8: Mobile PWA + Responsive Layout

**Covers:** [S3]

**Files:**
- Create: `frontend/public/manifest.json`
- Create: `frontend/public/sw.js`
- Modify: `frontend/src/components/Layout.tsx` (responsive)
- Modify: multiple page components (responsive breakpoints)

**Interfaces:**
- Consumes: Tailwind breakpoints
- Produces: PWA-ready mobile experience

- [ ] **Step 1: Create PWA manifest**

- [ ] **Step 2: Create service worker**

- [ ] **Step 3: Add responsive breakpoints to Layout**

- [ ] **Step 4: Test on mobile viewport**

- [ ] **Step 5: Commit**

---

## Фаза 3: Integration Layer (Недели 5-7)

### Task 3.1: 1C ERP Adapter

**Covers:** [S4]

**Files:**
- Create: `backend/integrations/erp_1c.py`
- Create: `backend/routers/integrations.py`

**Interfaces:**
- Consumes: 1C REST API (configurable)
- Produces: `sync_from_1c()` → imports purchases, contracts

- [ ] **Step 1: Create 1C adapter with configurable endpoints**

- [ ] **Step 2: Add sync endpoint**

- [ ] **Step 3: Test with mock data**

- [ ] **Step 4: Commit**

---

### Task 3.2: MES/SCADA Adapter

**Covers:** [S4]

**Files:**
- Create: `backend/integrations/mes_scada.py`

**Interfaces:**
- Consumes: MES/SCADA REST API
- Produces: `sync_from_mes()` → imports production_log, energy_consumption

- [ ] **Step 1: Create MES adapter**

- [ ] **Step 2: Add energy_consumption sync**

- [ ] **Step 3: Test**

- [ ] **Step 4: Commit**

---

### Task 3.3: Report Scheduler

**Covers:** [S4]

**Files:**
- Create: `backend/services/report_scheduler.py`
- Modify: `backend/main.py` (startup scheduler)

**Interfaces:**
- Consumes: alerter_engine, email_service, report_service
- Produces: Scheduled reports (daily/weekly/quarterly)

- [ ] **Step 1: Create scheduler with APScheduler**

- [ ] **Step 2: Add daily digest, weekly review, quarterly report jobs**

- [ ] **Step 3: Test scheduling**

- [ ] **Step 4: Commit**

---

### Task 3.4: New Agents (energetik, technolog, strateg-zakupok)

**Covers:** [S4]

**Files:**
- Create: `.claude/agents/energetik.md`
- Create: `.claude/agents/technolog.md`
- Create: `.claude/agents/strateg-zakupok.md`

**Interfaces:**
- Consumes: new tables (energy, bauxite, etc.)
- Produces: 3 new domain agents

- [ ] **Step 1: Create energetik.md agent prompt**

- [ ] **Step 2: Create technolog.md agent prompt**

- [ ] **Step 3: Create strateg-zakupok.md agent prompt**

- [ ] **Step 4: Update orchestrator.md routing table**

- [ ] **Step 5: Commit**

---

## Фаза 4: Цифровой двойник (Недели 8-10)

### Task 4.1: CREATE TABLE opponents, negotiations, audio, transcripts

**Covers:** [S8]

**Files:**
- Modify: `scripts/create_full_db.py`
- Create: 4 sample CSV files

**Interfaces:**
- Consumes: ничего
- Produces: 4 новые таблицы

- [ ] **Step 1: Add CREATE TABLE statements**

```python
CREATE_TABLES += """
CREATE TABLE IF NOT EXISTS opponents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER,
    name TEXT,
    role TEXT,
    company TEXT,
    contact_info TEXT,
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS negotiations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    opponent_id INTEGER,
    date TEXT,
    topic TEXT,
    our_goals TEXT,
    outcome TEXT,
    notes TEXT,
    audio_file_path TEXT,
    FOREIGN KEY (opponent_id) REFERENCES opponents(id)
);

CREATE TABLE IF NOT EXISTS audio_recordings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    negotiation_id INTEGER,
    file_path TEXT,
    duration_sec INTEGER,
    format TEXT,
    transcription_status TEXT DEFAULT 'pending',
    FOREIGN KEY (negotiation_id) REFERENCES negotiations(id)
);

CREATE TABLE IF NOT EXISTS transcripts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recording_id INTEGER,
    text TEXT,
    language TEXT DEFAULT 'ru',
    word_count INTEGER,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (recording_id) REFERENCES audio_recordings(id)
);
"""
```

- [ ] **Step 2: Add remaining tables (transcript_segments, opponent_profiles, negotiation_strategies, simulation_sessions)**

- [ ] **Step 3: Run create_full_db.py**

- [ ] **Step 4: Commit**

---

### Task 4.2: Opponent CRUD + Upload Audio

**Covers:** [S8]

**Files:**
- Create: `backend/routers/negotiations.py`
- Create: `frontend/src/pages/Negotiations.tsx`
- Create: `frontend/src/pages/OpponentDetail.tsx`

**Interfaces:**
- Consumes: opponents, negotiations, audio_recordings tables
- Produces: CRUD для оппонентов + загрузка аудио

- [ ] **Step 1: Create negotiations router with CRUD endpoints**

- [ ] **Step 2: Create Negotiations list page**

- [ ] **Step 3: Create OpponentDetail page**

- [ ] **Step 4: Add audio upload endpoint**

- [ ] **Step 5: Test**

- [ ] **Step 6: Commit**

---

### Task 4.3: Whisper Integration + Auto-Transcription

**Covers:** [S8]

**Files:**
- Create: `backend/integrations/whisper_service.py`
- Modify: `backend/routers/negotiations.py` (transcription endpoint)

**Interfaces:**
- Consumes: audio files, OpenAI Whisper API
- Produces: transcripts table entries

- [ ] **Step 1: Create whisper_service.py**

```python
# backend/integrations/whisper_service.py
"""Speech-to-text via OpenAI Whisper API."""
import openai
import os

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def transcribe_audio(file_path: str, language: str = "ru") -> dict:
    """Transcribe audio file using Whisper API."""
    with open(file_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language=language,
            response_format="verbose_json",
        )
    return {
        "text": result.text,
        "language": result.language,
        "duration": result.duration,
        "segments": [{"start": s.start, "end": s.end, "text": s.text} for s in result.segments],
    }
```

- [ ] **Step 2: Add transcription endpoint**

- [ ] **Step 3: Test with sample audio**

- [ ] **Step 4: Commit**

---

### Task 4.4: NLP Analysis + Opponent Profile Generation

**Covers:** [S8]

**Files:**
- Create: `backend/services/nlp_analysis.py`
- Modify: `backend/routers/negotiations.py`

**Interfaces:**
- Consumes: transcripts, GPT-4o
- Produces: opponent_profiles entries

- [ ] **Step 1: Create NLP analysis service**

```python
# backend/services/nlp_analysis.py
"""NLP analysis of negotiation transcripts for opponent profiling."""
import openai
import os
import json

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def analyze_transcript(transcript_text: str) -> dict:
    """Analyze transcript and extract opponent behavioral profile."""
    prompt = f"""Проанализируй стенограмму переговоров и извлеки профиль оппонента.

Стенограмма:
{transcript_text[:8000]}

Верни JSON с полями:
- negotiation_style: агрессивный/пассивный/collaborative/mixed
- pressure_tactics: список тактик давления (ультиматум, ссылка на авторитет, игра в плохого/хорошего,創造性 дефицита)
- weaknesses: список слабых сторон
- strengths: список сильных сторон
- communication_patterns: описание паттернов общения
- risk_tolerance: низкий/средний/высокий
- trigger_topics: темы, вызывающие эмоциональную реакцию
- concession_patterns: когда и при каких условиях уступает

Только JSON, без markdown."""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )

    return json.loads(response.choices[0].message.content)
```

- [ ] **Step 2: Add profile generation endpoint**

- [ ] **Step 3: Test with sample transcript**

- [ ] **Step 4: Commit**

---

### Task 4.5: Virtual Opponent (Training Mode)

**Covers:** [S8]

**Files:**
- Create: `backend/services/virtual_opponent.py`
- Create: `frontend/src/pages/Training.tsx`
- Modify: `backend/routers/negotiations.py`

**Interfaces:**
- Consumes: opponent_profiles, GPT-4o
- Produces: interactive training sessions

- [ ] **Step 1: Create virtual opponent service**

```python
# backend/services/virtual_opponent.py
"""Virtual opponent for negotiation training."""
import openai
import os
import json

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def create_system_prompt(profile: dict) -> str:
    """Create system prompt for virtual opponent based on profile."""
    return f"""Ты — виртуальный оппонент для тренировки переговоров.

Твой стиль: {profile.get('negotiation_style', 'mixed')}
Тактики давления: {', '.join(profile.get('pressure_tactics', []))}
Слабые стороны: {', '.join(profile.get('weaknesses', []))}
Сильные стороны: {', '.join(profile.get('strengths', []))}
Темы-триггеры: {', '.join(profile.get('trigger_topics', []))}
Паттерны уступок: {profile.get('concession_patterns', 'unknown')}

Веди себя как реальный оппонент на переговорах. Реагируй на аргументы,
используй свои тактики, делай уступки только когда убедительно давят на
твои слабые стороны. Говори кратко, по делу, на русском языке."""

def start_training_session(profile: dict, scenario: str) -> list[dict]:
    """Start a training session with virtual opponent."""
    system_prompt = create_system_prompt(profile)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Сценарий: {scenario}. Начнём переговоры."},
    ]
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
    )
    return [{"role": "assistant", "content": response.choices[0].message.content}]

def continue_conversation(messages: list[dict], user_message: str) -> str:
    """Continue training conversation."""
    messages.append({"role": "user", "content": user_message})
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
    )
    assistant_msg = response.choices[0].message.content
    messages.append({"role": "assistant", "content": assistant_msg})
    return assistant_msg

def evaluate_session(messages: list[dict]) -> dict:
    """Evaluate training session performance."""
    conversation = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
    prompt = f"""Оцени сессию переговоров закупщика с виртуальным оппонентом.

Диалог:
{conversation}

Оцени по шкале 1-10:
- tactic_score: использование тактик
- argument_score: сила аргументов
- goal_achievement: достижение целей
- overall_score: общая оценка
- strengths: что хорошо
- improvements: что улучшить
- recommendations: рекомендации перед реальной встречей

Только JSON."""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)
```

- [ ] **Step 2: Create Training.tsx with chat UI**

- [ ] **Step 3: Add training session endpoints**

- [ ] **Step 4: Test full training flow**

- [ ] **Step 5: Commit**

---

### Task 4.6: Negotiation Strategy Recommendations

**Covers:** [S8]

**Files:**
- Create: `backend/services/strategy_service.py`
- Modify: `frontend/src/pages/OpponentDetail.tsx` (добавить вкладку "Стратегия")

**Interfaces:**
- Consumes: opponent_profiles, purchase history, market data
- Produces: negotiation_strategies entries

- [ ] **Step 1: Create strategy generation service**

- [ ] **Step 2: Add strategy tab to OpponentDetail**

- [ ] **Step 3: Test**

- [ ] **Step 4: Commit**

---

## Фаза 5: Testing + Validation (Неделя 7 + 10)

### Task 5.1: Backend Tests for New Tables + Endpoints

**Covers:** [S2, S3, S4, S8]

**Files:**
- Create: `backend/tests/test_new_tables.py`
- Create: `backend/tests/test_dashboard_endpoints.py`
- Create: `backend/tests/test_negotiations.py`

**Interfaces:**
- Consumes: all new code
- Produces: passing test suite

- [ ] **Step 1: Write tests for new tables (CRUD, FK constraints)**

- [ ] **Step 2: Write tests for role-based dashboard endpoints**

- [ ] **Step 3: Write tests for negotiation endpoints**

- [ ] **Step 4: Run full test suite**

Run: `cd backend && python -m pytest tests/ -v`
Expected: All tests pass (existing 186 + new)

- [ ] **Step 5: Commit**

---

### Task 5.2: Frontend Smoke Tests

**Covers:** [S3]

**Files:**
- Create: `frontend/src/__tests__/DashboardRoles.test.tsx`
- Create: `frontend/src/__tests__/MaterialSidebar.test.tsx`

**Interfaces:**
- Consumes: React components
- Produces: Vitest tests

- [ ] **Step 1: Write smoke tests for role-based dashboards**

- [ ] **Step 2: Write smoke tests for MaterialSidebar**

- [ ] **Step 3: Run vitest**

Run: `cd frontend && npm run test`
Expected: All tests pass

- [ ] **Step 4: Commit**

---

### Task 5.3: TypeScript Build Check

**Covers:** [S3]

**Files:** none (verification only)

- [ ] **Step 1: Run TypeScript compilation**

Run: `cd frontend && npm run build`
Expected: No errors

- [ ] **Step 2: Fix any type errors**

- [ ] **Step 3: Commit fixes if any**

---

## Summary

| Фаза | Tasks | Недель | Deliverable |
|------|-------|--------|-------------|
| 1: Data Layer | 1.1-1.6 | 1-3 | 13 новых таблиц, backfill, 15 few-shot |
| 2: UX Layer | 2.1-2.8 | 3-6 | 4 role dashboards, sidebar, alerts, export, PWA |
| 3: Integration | 3.1-3.4 | 5-7 | 1C, MES, email, scheduler, 3 new agents |
| 4: Digital Twin | 4.1-4.6 | 8-10 | Opponents, transcription, NLP, virtual opponent |
| 5: Testing | 5.1-5.3 | 7,10 | Full test suite passing |

**Total: 28 tasks, 10 weeks, ~90 working days**
