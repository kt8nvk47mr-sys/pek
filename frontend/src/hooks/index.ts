import { useQuery, useMutation } from '@tanstack/react-query'
import {
  getKPI, getPriceTrend, getSupplierComparison, getMarketComparison,
  getForecast, getInventory, getLogistics, getLogisticsCounts, getBudget, getAlerts,
  getAlertsSummary, getPricingFormulas, getFormulaDetail, calculatePrice,
  runSensitivity, runBacktest, compareContracts, getVolumeDiscount,
  getDigestNews, getDigestMarket, getDigestKeywords, getGlobalFlows,
  getInventorySparkline, getBudgetTreemap, getSeasonalHeatmap,
  sendChat,
} from '../api/client'
import type {
  KPIMetrics, PriceTrend, SupplierComparison, MarketComparison,
  ForecastResult, InventoryItem, LogisticsItem, BudgetResult,
  Alert, AlertsSummary, PricingFormula, FormulaDetail,
  PriceCalcResult, SensitivityResult, CompareResult, VolumeDiscountResult,
  BacktestResult, DigestTopic, DigestMarket, TradeFlow,
  InventorySparkline, BudgetTreemapItem, SeasonalHeatmap, DigestKeyword,
  ChatResponse,
} from '../api/types'

// === Dashboard ===

export function useKpi() {
  return useQuery<KPIMetrics>({ queryKey: ['kpi'], queryFn: getKPI })
}

export function usePriceTrend(months = 12) {
  return useQuery<PriceTrend[]>({ queryKey: ['priceTrend', months], queryFn: () => getPriceTrend(months) })
}

export function useSupplierComparison() {
  return useQuery<SupplierComparison[]>({ queryKey: ['supplierComparison'], queryFn: getSupplierComparison })
}

export function useMarketComparison() {
  return useQuery<MarketComparison[]>({ queryKey: ['marketComparison'], queryFn: getMarketComparison })
}

export function useForecast(series: 'pitch' | 'coke' | 'market', months = 6) {
  return useQuery<ForecastResult>({ queryKey: ['forecast', series, months], queryFn: () => getForecast(series, months) })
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
    queryFn: () => getPricingFormulas(contractId),
  })
}

export function useFormulaDetail(formulaId: string | null) {
  return useQuery<FormulaDetail>({
    queryKey: ['formulaDetail', formulaId],
    queryFn: () => getFormulaDetail(formulaId!),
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
    queryFn: () => getVolumeDiscount(contractId!),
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

// === V4: Sparkline ===

export function useInventorySparkline() {
  return useQuery<InventorySparkline[]>({
    queryKey: ['inventorySparkline'],
    queryFn: getInventorySparkline,
    staleTime: 60_000,
  })
}

// === V2: Treemap ===

export function useBudgetTreemap(year = new Date().getFullYear()) {
  return useQuery<BudgetTreemapItem[]>({
    queryKey: ['budgetTreemap', year],
    queryFn: () => getBudgetTreemap(year),
  })
}

// === V1: Heatmap ===

export function useSeasonalHeatmap() {
  return useQuery<SeasonalHeatmap[]>({
    queryKey: ['seasonalHeatmap'],
    queryFn: getSeasonalHeatmap,
    staleTime: 60_000,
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
