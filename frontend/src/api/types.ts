// === Dashboard ===
export interface KPIMetrics {
  total_purchases: number
  total_volume: number
  avg_price: number
  fail_rate: number
  inventory_days?: number
  overdue_deliveries: number
}

export interface ForecastPoint {
  month: string
  value: number
  lower?: number
  upper?: number
}

export interface ForecastResult {
  series_name: string
  method: string
  alpha: number
  historical: ForecastPoint[]
  forecast: ForecastPoint[]
}

export interface SupplierComparison {
  supplier_name: string
  deliveries: number
  total_volume: number
  avg_price: number
  pass_rate_pct: number
}

export interface PriceTrend {
  month: string
  avg_price: number
  min_price: number
  max_price: number
  purchases_count: number
}

export interface MarketComparison {
  month: string
  our_price: number
  market_price: number
  diff_rub: number
}

// === Inventory ===
export interface InventoryFilters {
  material_type?: string
  plant?: string
  search?: string
}

export interface InventoryItem {
  date: string
  plant: string
  warehouse: string
  material_type: string
  material_grade: string
  volume_tons: number
  min_safety_stock_tons: number
  days_of_stock: number
}

// === Logistics ===
export interface LogisticsFilters {
  status?: string
  transporter?: string
  date_from?: string
  date_to?: string
  search?: string
}

export interface LogisticsItem {
  purchase_id: string
  ship_date: string
  current_status: string
  eta_date: string
  actual_arrival_date: string
  transporter: string
  deviation_days: number
}

// === Zakupshchik Dashboard ===
export interface ZakupshchikTransitItem {
  purchase_id: string
  ship_date: string
  current_status: string
  eta_date: string
  actual_arrival_date: string
  transporter: string
  transport_number: string
  deviation_days: number
  deviation_reason: string
  supplier_name: string | null
}

export interface ZakupshchikOverdueItem {
  purchase_id: string
  ship_date: string
  current_status: string
  eta_date: string
  actual_arrival_date: string
  transporter: string
  transport_number: string
  deviation_days: number
  deviation_reason: string
  supplier_name: string | null
}

export interface ZakupshchikInventoryItem {
  date: string
  plant: string
  warehouse: string
  material_type: string
  material_grade: string
  volume_tons: number
  min_safety_stock_tons: number
  max_capacity_tons: number
  days_of_stock: number
  notes: string
}

export interface ZakupshchikDashboard {
  in_transit: ZakupshchikTransitItem[]
  overdue: ZakupshchikOverdueItem[]
  inventory: ZakupshchikInventoryItem[]
}

// === Analitik Dashboard ===
export interface AnalitikPriceTrend {
  date: string
  material_name: string
  price_per_ton: number
}

export interface AnalitikSupplierComparison {
  name: string
  purchases: number
  avg_price: number
}

export interface AnalitikMaterialSummary {
  material_category: string
  count: number
  total: number
}

export interface AnalitikDashboard {
  price_trends: AnalitikPriceTrend[]
  supplier_comparison: AnalitikSupplierComparison[]
  material_summary: AnalitikMaterialSummary[]
}

// === Rukovoditel Dashboard ===
export interface RukovoditelBudgetItem {
  material_category: string
  planned: number
  planned_volume: number
}

export interface RukovoditelContractItem {
  contract_id: string
  supplier_name: string
  date_signed: string
  date_start: string
  date_end: string
  volume_tons: number
  price_per_ton: number
  status: string
}

export interface RukovoditelRiskItem {
  name: string
  delays: number
}

export interface RukovoditelDashboard {
  budget: RukovoditelBudgetItem[]
  upcoming_contracts: RukovoditelContractItem[]
  risk_summary: RukovoditelRiskItem[]
}

// === Director Dashboard ===
export interface DirectorCostBreakdown {
  material_grade: string
  total: number
}

export interface DirectorAnnualTrend {
  month: string
  total: number
}

export interface DirectorRoi {
  raw_material_cost: number
  estimated_revenue: number
}

export interface DirectorDashboard {
  cost_breakdown: DirectorCostBreakdown[]
  annual_trend: DirectorAnnualTrend[]
  roi: DirectorRoi[]
}

// === Chat ===
export interface NavigationLink {
  path: string
  label: string
}

export interface ChatResponse {
  sql: string | null
  answer: string
  data: Record<string, unknown>[] | null
  error: string | null
  navigation: NavigationLink[] | null
}

// === Budget ===
export interface BudgetQuarter {
  quarter: string
  planned: number
  fact: number
  deviation: number
  deviation_pct: number
}

export interface BudgetDetail {
  year: number
  quarter: string
  category: string
  plant: string
  planned_volume: number | null
  planned_amount: number
  fact_volume: number
  fact_amount: number
  volume_deviation: number
  amount_deviation: number
  amount_deviation_pct: number
  notes: string
}

export interface BudgetResult {
  year: number
  total_planned: number
  total_fact: number
  total_deviation: number
  total_deviation_pct: number
  quarterly_summary: BudgetQuarter[]
  details: BudgetDetail[]
}

// === Alerts ===
export interface Alert {
  id: string
  type: string
  severity: string
  title: string
  message: string
  created_at: string
  data: Record<string, unknown> | null
}

export interface AlertsSummary {
  total: number
  critical: number
  warning: number
  info: number
}

// === Digest ===
export interface DigestNewsItem {
  title: string
  link: string
  source: string
  summary: string
  published: string
  score: number
}

export interface DigestTopic {
  label: string
  items: DigestNewsItem[]
}

export interface DigestMarket {
  currencies: Record<string, { value: number; name: string; change?: number; change_pct?: number }>
  commodities: Record<string, { price: number; source: string }>
  stocks: { aluminum_tonnes: number; source: string } | null
}

// === WorldMap ===
export interface TradeFlow {
  source_country: string
  dest_country: string
  material: string
  volume_tons: number
  year: number
}

// === Pricing ===
export interface FormulaComponent {
  name: string
  value: number | null
  unit: string
  description: string
}

export interface FormulaDetail {
  formula_id: string
  contract_id: string
  supplier_id: string
  formula_type: 'fixed' | 'floating' | 'hybrid'
  base_price: FormulaComponent
  indexation: FormulaComponent | null
  premium_discount: FormulaComponent | null
  volume_discount: { threshold_tons: number; discount_pct: number } | null
  logistics: { cost_per_ton: number; included: boolean } | null
  penalty_per_day_pct: number | null
  valid_from: string | null
  valid_to: string | null
  notes: string
}

export interface PricingFormula {
  formula_id: string
  contract_id: string
  supplier_id: string
  formula_type: 'fixed' | 'floating' | 'hybrid'
  base_price: number
  currency: string
  indexation: string | null
  premium_discount: number | null
  volume_discount_threshold: number | null
  volume_discount_pct: number | null
  logistics_cost_per_ton: number | null
  logistics_included: boolean
  penalty_per_day_pct: number | null
  valid_from: string | null
  valid_to: string | null
  notes: string
}

export interface PriceBreakdown {
  base_price_ton: number
  indexation_adjustment: number
  premium_discount_amount: number
  volume_discount_amount: number
  logistics_cost_ton: number
  penalty_per_day: number
}

export interface PriceCalcResult {
  formula_id: string
  contract_id: string
  supplier_id: string
  formula_type: string
  breakdown: PriceBreakdown
  final_price_ton: number
  currency: string
  volume_tons: number
  total_cost: number
  components: { name: string; value: number; unit: string; description: string }[]
}

export interface SensitivityItem {
  parameter: string
  base_value: number
  delta_pct: number
  price_before: number
  price_after: number
  price_change: number
  price_change_pct: number
}

export interface SensitivityResult {
  contract_id: string
  formula_type: string
  base_price_ton: number
  currency: string
  delta_pct: number
  results: SensitivityItem[]
}

export interface CompareContract {
  contract_id: string
  supplier_id: string
  formula_type: string
  base_price: number
  final_price_ton: number
  total_cost: number
  currency: string
  components: { name: string; value: number; unit: string; description: string }[]
}

export interface CompareResult {
  volume_tons: number
  currency: string
  contracts: CompareContract[]
  cheapest: string
  most_expensive: string
  price_spread: number
}

export interface VolumeDiscountTier {
  volume_tons: number
  has_discount: boolean
  discount_pct: number
  effective_price: number
  savings_per_ton: number
  total_savings: number
}

export interface VolumeDiscountResult {
  has_discount: boolean
  threshold_tons?: number
  discount_pct?: number
  tiers: VolumeDiscountTier[]
}

export interface BacktestMonth {
  period: string
  formula_price: number
  market_price: number
  export_parity?: number
  diff_rub: number
  diff_pct: number
  savings_if_fixed: number
}

export interface BacktestResult {
  contract_id: string
  formula_type: string
  months: number
  summary: {
    avg_formula_price: number
    avg_market_price: number
    avg_diff_rub: number
    avg_diff_pct: number
    total_savings_if_fixed: number
  }
  monthly: BacktestMonth[]
}

// === V4: Sparkline ===
export interface InventorySparkline {
  plant: string
  warehouse: string
  material_type: string
  material_grade: string
  date: string
  volume_tons: number
}

// === V2: Treemap ===
export interface BudgetTreemapItem {
  name: string
  category: string
  plant: string
  size: number
  fact: number
}

// === V1: Heatmap ===
export interface SeasonalHeatmap {
  month: string
  plant: string
  volume_tons: number
  purchases_count: number
}

// === V5: Word Cloud ===
export interface DigestKeyword {
  text: string
  count: number
  weight: number
}
