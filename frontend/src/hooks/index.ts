import { useQuery, useMutation } from '@tanstack/react-query'
import {
  getKPI, getPriceTrend, getMarketComparison,
  getInventory, getLogistics, getLogisticsCounts, getBudget, getAlerts,
  getAlertsSummary, getPricingFormulas, getFormulaDetail, calculatePrice,
  runSensitivity, runBacktest, compareContracts, getVolumeDiscount,
  getDigestNews, getDigestMarket, getDigestKeywords, getGlobalFlows,
  sendChat, getZakupshchikDashboard, getAnalitikDashboard,
  getRukovoditelDashboard, getDirectorDashboard,
} from '../api/client'
import type {
  KPIMetrics, PriceTrend, MarketComparison,
  InventoryItem, LogisticsItem, BudgetResult,
  Alert, AlertsSummary, PricingFormula, FormulaDetail,
  PriceCalcResult, SensitivityResult, CompareResult, VolumeDiscountResult,
  BacktestResult, DigestTopic, DigestMarket, TradeFlow,
  DigestKeyword, ChatResponse, ZakupshchikDashboard, AnalitikDashboard,
  RukovoditelDashboard, DirectorDashboard,
} from '../api/types'

export { useWebSocket } from './useWebSocket'
export { useChatStream } from './useChatStream'
export { useTrainingSession } from './useTrainingSession'
export { useTTS } from './useTTS'
export { useSortable } from './useSortable'

// === Dashboard ===

export function useKpi() {
  return useQuery<KPIMetrics>({ queryKey: ['kpi'], queryFn: getKPI })
}

export function usePriceTrend(months = 12) {
  return useQuery<PriceTrend[]>({ queryKey: ['priceTrend', months], queryFn: () => getPriceTrend(months) })
}

export function useMarketComparison() {
  return useQuery<MarketComparison[]>({ queryKey: ['marketComparison'], queryFn: getMarketComparison })
}

// === Inventory ===

export function useInventory(page: number, pageSize: number, filters?: { material_type?: string; plant?: string; search?: string }) {
  return useQuery<{ items: InventoryItem[]; total: number }>({
    queryKey: ['inventory', page, pageSize, filters],
    queryFn: () => getInventory(page, pageSize, filters),
  })
}

// === Logistics ===

export function useLogistics(page: number, pageSize: number, filters?: { status?: string; transporter?: string; date_from?: string; date_to?: string; search?: string }) {
  return useQuery<{ items: LogisticsItem[]; total: number }>({
    queryKey: ['logistics', page, pageSize, filters],
    queryFn: () => getLogistics(page, pageSize, filters),
  })
}

export function useLogisticsCounts() {
  return useQuery<Record<string, number>>({
    queryKey: ['logisticsCounts'],
    queryFn: getLogisticsCounts,
    staleTime: 60_000,
  })
}

// === Budget ===

export function useBudget(year = new Date().getFullYear()) {
  return useQuery<BudgetResult>({ queryKey: ['budget', year], queryFn: () => getBudget(year) })
}

// === Alerts ===

export function useAlerts() {
  return useQuery<Alert[]>({ queryKey: ['alerts'], queryFn: getAlerts, staleTime: 60_000 })
}

export function useAlertsSummary() {
  return useQuery<AlertsSummary>({ queryKey: ['alertsSummary'], queryFn: getAlertsSummary, staleTime: 60_000 })
}

// === Pricing ===

export function usePricingFormulas(contractId?: string) {
  return useQuery<{ count: number; formulas: PricingFormula[] }>({
    queryKey: ['pricingFormulas', contractId],
    queryFn: () => getPricingFormulas(contractId) as Promise<{ count: number; formulas: PricingFormula[] }>,
  })
}

export function useFormulaDetail(formulaId: string | null) {
  return useQuery<FormulaDetail>({
    queryKey: ['formulaDetail', formulaId],
    queryFn: () => getFormulaDetail(formulaId!) as Promise<FormulaDetail>,
    enabled: !!formulaId,
  })
}

export function useCalculatePrice() {
  return useMutation<PriceCalcResult, Error, { contractId: string; volumeTons: number; marketIndices?: Record<string, number> }>({
    mutationFn: ({ contractId, volumeTons, marketIndices }) => calculatePrice(contractId, volumeTons, marketIndices),
  })
}

export function useSensitivity() {
  return useMutation<SensitivityResult, Error, {
    contractId: string; volumeTons: number; deltaPct: number;
    marketIndices?: Record<string, number>; parameters?: string[]
  }>({
    mutationFn: ({ contractId, volumeTons, deltaPct, marketIndices, parameters }) =>
      runSensitivity(contractId, volumeTons, deltaPct, marketIndices, parameters),
  })
}

export function useBacktest() {
  return useMutation<BacktestResult, Error, {
    contractId: string; volumeTons: number; months: number;
    marketIndices?: Record<string, number>
  }>({
    mutationFn: ({ contractId, volumeTons, months, marketIndices }) =>
      runBacktest(contractId, volumeTons, months, marketIndices),
  })
}

export function useCompareContracts() {
  return useMutation<CompareResult, Error, {
    contractIds: string[]; volumeTons: number; marketIndices?: Record<string, number>
  }>({
    mutationFn: ({ contractIds, volumeTons, marketIndices }) =>
      compareContracts(contractIds, volumeTons, marketIndices),
  })
}

export function useVolumeDiscount(contractId: string | null) {
  return useQuery<VolumeDiscountResult>({
    queryKey: ['volumeDiscount', contractId],
    queryFn: () => getVolumeDiscount(contractId!) as Promise<VolumeDiscountResult>,
    enabled: !!contractId,
  })
}

// === Digest ===

export function useDigestNews(topics?: string) {
  return useQuery<{ topics: Record<string, DigestTopic>; total: number }>({
    queryKey: ['digestNews', topics],
    queryFn: () => getDigestNews(topics),
  })
}

export function useDigestMarket() {
  return useQuery<DigestMarket>({ queryKey: ['digestMarket'], queryFn: getDigestMarket })
}

// === WorldMap ===

export function useGlobalFlows() {
  return useQuery<{ flows: TradeFlow[] }>({ queryKey: ['globalFlows'], queryFn: getGlobalFlows })
}

// === Chat ===

export function useChatMutation() {
  return useMutation<ChatResponse, Error, { question: string; model?: string }>({
    mutationFn: ({ question, model }) => sendChat(question, model),
  })
}

// === V5: Word Cloud ===

export function useDigestKeywords() {
  return useQuery<{ words: DigestKeyword[] }>({
    queryKey: ['digestKeywords'],
    queryFn: getDigestKeywords,
    staleTime: 300_000,
  })
}

// === Zakupshchik Dashboard ===

export function useZakupshchikDashboard() {
  return useQuery<ZakupshchikDashboard>({
    queryKey: ['zakupshchikDashboard'],
    queryFn: getZakupshchikDashboard,
    staleTime: 60_000,
  })
}

// === Analitik Dashboard ===

export function useAnalitikDashboard() {
  return useQuery<AnalitikDashboard>({
    queryKey: ['analitikDashboard'],
    queryFn: getAnalitikDashboard,
    staleTime: 60_000,
  })
}

// === Rukovoditel Dashboard ===

export function useRukovoditelDashboard() {
  return useQuery<RukovoditelDashboard>({
    queryKey: ['rukovoditelDashboard'],
    queryFn: getRukovoditelDashboard,
    staleTime: 60_000,
  })
}

// === Director Dashboard ===

export function useDirectorDashboard() {
  return useQuery<DirectorDashboard>({
    queryKey: ['directorDashboard'],
    queryFn: getDirectorDashboard,
    staleTime: 60_000,
  })
}
