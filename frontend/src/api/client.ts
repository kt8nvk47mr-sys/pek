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

function getAuthHeaders(): Record<string, string> {
  const token = localStorage.getItem('genbi_token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function get<T>(path: string, params?: Record<string, string | number | undefined>): Promise<T> {
  const url = new URL(BASE + path, window.location.origin)
  if (params) {
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined) url.searchParams.set(k, String(v))
    }
  }
  const res = await fetch(url.pathname + url.search, {
    signal: AbortSignal.timeout(TIMEOUT),
    headers: getAuthHeaders(),
  })
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  return res.json()
}

async function post<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(BASE + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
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

// Chat History
export interface ChatHistorySession {
  id: string
  title: string | null
  created_at: string
  updated_at: string
}

export interface ChatHistoryMessage {
  role: 'user' | 'assistant'
  content: string
  sql?: string
  data?: Record<string, unknown>[]
  navigation?: { path: string; label: string }[]
  created_at: string
}

export const getChatSessions = () =>
  get<{ sessions: ChatHistorySession[] }>('/chat/history/sessions')

export const createChatSession = () =>
  post<ChatHistorySession>('/chat/history/sessions')

export const getChatMessages = (sessionId: string) =>
  get<ChatHistoryMessage[]>(`/chat/history/sessions/${sessionId}/messages`)

export const addChatMessage = (sessionId: string, message: { role: string; content: string; sql?: string; data?: unknown; navigation?: unknown }) =>
  post<{ ok: boolean }>(`/chat/history/sessions/${sessionId}/messages`, message)

export const deleteChatSession = (sessionId: string) =>
  fetch(`/api/chat/history/sessions/${sessionId}`, {
    method: 'DELETE',
    headers: { Authorization: `Bearer ${localStorage.getItem('genbi_token') ?? ''}` },
  }).then(r => r.json())

export interface StreamEvent {
  type: 'token' | 'sql' | 'data' | 'navigation' | 'error' | 'done'
  content?: string
  sql?: string
  data?: Record<string, unknown>[]
  navigation?: { path: string; label: string }[]
  message?: string
}

export async function* sendChatStream(question: string, model = 'gpt-4o'): AsyncGenerator<StreamEvent> {
  const res = await fetch('/api/chat/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, model }),
  })

  if (!res.ok) {
    yield { type: 'error', message: `API error: ${res.status}` }
    return
  }

  const reader = res.body!.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop()!

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        try {
          const event = JSON.parse(line.slice(6)) as StreamEvent
          yield event
        } catch { /* ignore parse errors */ }
      }
    }
  }
}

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
