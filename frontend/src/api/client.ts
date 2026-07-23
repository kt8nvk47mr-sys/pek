import type {
  KPIMetrics, PriceTrend, MarketComparison,
  InventoryItem, LogisticsItem, BudgetResult,
  Alert, AlertsSummary, PricingFormula, FormulaDetail,
  PriceCalcResult, SensitivityResult, CompareResult, VolumeDiscountResult,
  BacktestResult, DigestTopic, DigestMarket, TradeFlow,
  DigestKeyword, ChatResponse, ZakupshchikDashboard, AnalitikDashboard,
  RukovoditelDashboard, DirectorDashboard,
} from './types'

const BASE = '/api'
const TIMEOUT = 30000

async function get<T>(path: string, params?: Record<string, string | number | undefined>): Promise<T> {
  const url = new URL(path, window.location.origin)
  if (params) {
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined) url.searchParams.set(k, String(v))
    }
  }
  const res = await fetch(url.pathname + url.search, { signal: AbortSignal.timeout(TIMEOUT) })
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  return res.json()
}

async function post<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(BASE + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(TIMEOUT),
  })
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  return res.json()
}

// KPI
export const getKPI = () => get<KPIMetrics>('/kpi')

// Analytics
export const getPriceTrend = (months = 12) => get<PriceTrend[]>('/analytics/price-trend', { months })
export const getMarketComparison = () => get<MarketComparison[]>('/analytics/market-comparison')
export const getGlobalFlows = () => get<{ flows: TradeFlow[] }>('/analytics/global-flows')

// Inventory
export const getInventory = (page = 1, pageSize = 20, filters?: { material_type?: string; plant?: string; search?: string }) =>
  get<{ items: InventoryItem[]; total: number }>('/inventory/', { page, page_size: pageSize, ...filters })

// Logistics
export const getLogistics = (page = 1, pageSize = 20, filters?: { status?: string; transporter?: string; date_from?: string; date_to?: string; search?: string }) =>
  get<{ items: LogisticsItem[]; total: number }>('/logistics/', { page, page_size: pageSize, ...filters })

export const getLogisticsCounts = () => get<Record<string, number>>('/logistics/counts')

// Alerts
export const getAlerts = () => get<{ alerts: Alert[] }>('/alerts/').then(r => r.alerts)
export const getAlertsSummary = () => get<AlertsSummary>('/alerts/summary')

// Budget
export const getBudget = (year = 2025) => get<BudgetResult>('/budget/', { year })

// Chat
export const sendChat = (question: string, model = 'gpt-4o') => post<ChatResponse>('/chat/', { question, model })

// Pricing
export const getPricingFormulas = (contractId?: string) =>
  get<{ count: number; formulas: PricingFormula[] }>('/pricing/formulas', contractId ? { contract_id: contractId } : {})

export const calculatePrice = (contractId: string, volumeTons: number, marketIndices?: Record<string, number>) =>
  post<PriceCalcResult>('/pricing/calculate', {
    contract_id: contractId,
    volume_tons: volumeTons,
    market_indices: marketIndices || {},
  })

export const runSensitivity = (
  contractId: string,
  volumeTons: number,
  deltaPct: number,
  marketIndices?: Record<string, number>,
  parameters?: string[]
) =>
  post<SensitivityResult>('/pricing/sensitivity', {
    contract_id: contractId,
    volume_tons: volumeTons,
    delta_pct: deltaPct,
    market_indices: marketIndices || {},
    parameters: parameters || null,
  })

export const runBacktest = (
  contractId: string,
  volumeTons: number,
  months: number,
  marketIndices?: Record<string, number>
) =>
  post<BacktestResult>('/pricing/backtest', {
    contract_id: contractId,
    volume_tons: volumeTons,
    months,
    market_indices: marketIndices || {},
  })

export const compareContracts = (contractIds: string[], volumeTons: number, marketIndices?: Record<string, number>) =>
  post<CompareResult>('/pricing/compare', {
    contract_ids: contractIds,
    volume_tons: volumeTons,
    market_indices: marketIndices || {},
  })

export const getVolumeDiscount = (contractId: string) =>
  get<VolumeDiscountResult>(`/pricing/volume-discount/${contractId}`)

export const getFormulaDetail = (formulaId: string) =>
  get<FormulaDetail>(`/pricing/formulas/${formulaId}`)

// Digest
export const getDigestNews = (topics?: string) =>
  get<{ topics: Record<string, DigestTopic>; total: number }>('/digest/news', topics ? { topics } : {})

export const getDigestMarket = () => get<DigestMarket>('/digest/market')
export const getDigestKeywords = () => get<{ words: DigestKeyword[] }>('/digest/keywords')

// Zakupshchik Dashboard
export const getZakupshchikDashboard = () => get<ZakupshchikDashboard>('/dashboard/zakupshchik')

// Analitik Dashboard
export const getAnalitikDashboard = () => get<AnalitikDashboard>('/dashboard/analitik')

// Rukovoditel Dashboard
export const getRukovoditelDashboard = () => get<RukovoditelDashboard>('/dashboard/rukovoditel')

// Director Dashboard
export const getDirectorDashboard = () => get<DirectorDashboard>('/dashboard/director')

// Health / Demo mode
export const getHealthStatus = () => fetch('/api/health').then(r => r.json())
