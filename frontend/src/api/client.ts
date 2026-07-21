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

export const getGlobalFlows = () =>
  api.get('/analytics/global-flows').then((r) => r.data)

// Inventory
export const getInventory = (page = 1, pageSize = 20, filters?: { material_type?: string; plant?: string; search?: string }) =>
  api.get('/inventory/', { params: { page, page_size: pageSize, ...filters } }).then((r) => r.data)

// Logistics
export const getLogistics = (page = 1, pageSize = 20, filters?: { status?: string; transporter?: string; date_from?: string; date_to?: string; search?: string }) =>
  api.get('/logistics/', { params: { page, page_size: pageSize, ...filters } }).then((r) => r.data)

export const getLogisticsCounts = () =>
  api.get('/logistics/counts').then((r) => r.data)

// KPI
export const getKPI = () =>
  api.get('/kpi').then((r) => r.data)

// Forecast
export const getForecast = (series: 'pitch' | 'coke' | 'market', months = 6) =>
  api.get(`/forecast/${series}`, { params: { months } }).then((r) => r.data)

// Alerts
export const getAlerts = () =>
  api.get('/alerts/').then((r) => r.data.alerts)

export const getAlertsSummary = () =>
  api.get('/alerts/summary').then((r) => r.data)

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

// Digest
export const getDigestNews = (topics?: string) =>
  api.get('/digest/news', { params: topics ? { topics } : {} }).then((r) => r.data)

export const getDigestMarket = () =>
  api.get('/digest/market').then((r) => r.data)

export const getDigestKeywords = () =>
  api.get('/digest/keywords').then((r) => r.data)

// Inventory sparkline
export const getInventorySparkline = () =>
  api.get('/inventory/sparkline').then((r) => r.data)

// Budget treemap
export const getBudgetTreemap = (year = new Date().getFullYear()) =>
  api.get('/budget/treemap', { params: { year } }).then((r) => r.data)

// Seasonal heatmap
export const getSeasonalHeatmap = () =>
  api.get('/analytics/seasonal-heatmap').then((r) => r.data)

// Health / Demo mode
export const getHealthStatus = () =>
  fetch('/health').then((r) => r.json())
