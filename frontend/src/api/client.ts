import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

// Suppliers
export const getSupplierComparison = () =>
  api.get('/suppliers/comparison').then((r) => r.data)

// Analytics
export const getPriceTrend = (months = 12) =>
  api.get(`/analytics/price-trend?months=${months}`).then((r) => r.data)

export const getMarketComparison = () =>
  api.get('/analytics/market-comparison').then((r) => r.data)

// Inventory
export interface InventoryFilters {
  material_type?: string
  plant?: string
  search?: string
}

export const getInventory = (page = 1, pageSize = 20, filters?: InventoryFilters) =>
  api.get('/inventory/', { params: { page, page_size: pageSize, ...filters } }).then((r) => r.data)

// Logistics
export interface LogisticsFilters {
  status?: string
  transporter?: string
  date_from?: string
  date_to?: string
  search?: string
}

export const getLogistics = (page = 1, pageSize = 20, filters?: LogisticsFilters) =>
  api.get('/logistics/', { params: { page, page_size: pageSize, ...filters } }).then((r) => r.data)

// KPI
export const getKPI = () =>
  api.get('/kpi').then((r) => r.data)

// Forecast
export const getForecast = (series: 'pitch' | 'coke' | 'market', months = 6) =>
  api.get(`/forecast/${series}`, { params: { months } }).then((r) => r.data)

// Alerts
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

export const getAlerts = () =>
  api.get('/alerts/').then((r) => r.data.alerts as Alert[])

export const getAlertsSummary = () =>
  api.get('/alerts/summary').then((r) => r.data as AlertsSummary)

// Budget
export const getBudget = (year = 2025) =>
  api.get('/budget/', { params: { year } }).then((r) => r.data)

// Chat
export const sendChat = (question: string, model = 'gpt-4o') =>
  api.post('/chat/', { question, model }).then((r) => r.data)

// Pricing
export const getPricingFormulas = (contractId?: string) =>
  api.get('/pricing/formulas', { params: contractId ? { contract_id: contractId } : {} }).then((r) => r.data)

export const calculatePrice = (contractId: string, volumeTons: number, marketIndices?: Record<string, number>) =>
  api.post('/pricing/calculate', {
    contract_id: contractId,
    volume_tons: volumeTons,
    market_indices: marketIndices || {},
  }).then((r) => r.data)

export const runSensitivity = (
  contractId: string,
  volumeTons: number,
  deltaPct: number,
  marketIndices?: Record<string, number>,
  parameters?: string[]
) =>
  api.post('/pricing/sensitivity', {
    contract_id: contractId,
    volume_tons: volumeTons,
    delta_pct: deltaPct,
    market_indices: marketIndices || {},
    parameters: parameters || null,
  }).then((r) => r.data)

export const runBacktest = (
  contractId: string,
  volumeTons: number,
  months: number,
  marketIndices?: Record<string, number>
) =>
  api.post('/pricing/backtest', {
    contract_id: contractId,
    volume_tons: volumeTons,
    months,
    market_indices: marketIndices || {},
  }).then((r) => r.data)

export const compareContracts = (contractIds: string[], volumeTons: number, marketIndices?: Record<string, number>) =>
  api.post('/pricing/compare', {
    contract_ids: contractIds,
    volume_tons: volumeTons,
    market_indices: marketIndices || {},
  }).then((r) => r.data)

export const getVolumeDiscount = (contractId: string) =>
  api.get(`/pricing/volume-discount/${contractId}`).then((r) => r.data)

export const getFormulaDetail = (formulaId: string) =>
  api.get(`/pricing/formulas/${formulaId}`).then((r) => r.data)
