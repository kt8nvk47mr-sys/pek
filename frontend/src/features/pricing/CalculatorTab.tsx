import { useState, useCallback } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { useTheme } from '../../context/ThemeContext'
import { tooltipStyle, gridColor, tickColor } from '../../lib/chartTheme'
import { Card, Button } from '../../components/ui'
import { BreakdownRow } from './shared'
import SensitivityTornado from './SensitivityTornado'
import ErrorState from '../../components/shared/ErrorState'
import { usePricingFormulas, useCalculatePrice, useSensitivity, useVolumeDiscount } from '../../hooks'

export default function CalculatorTab() {
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const { data: formulasData, isError: formulasError, refetch: refetchFormulas } = usePricingFormulas()
  const formulas = formulasData?.formulas ?? []
  const [selectedContract, setSelectedContract] = useState('')
  const [volume, setVolume] = useState(500)
  const [fxRate, setFxRate] = useState(85)
  const [fxBase, setFxBase] = useState(85)
  const [cpi, setCpi] = useState(100)
  const [cpiBase, setCpiBase] = useState(100)
  const [commodity, setCommodity] = useState(0)
  const [commodityBase, setCommodityBase] = useState(1)

  if (formulasError) return <ErrorState message="Не удалось загрузить формулы" onRetry={() => refetchFormulas()} />

  const calcMutation = useCalculatePrice()
  const sensMutation = useSensitivity()
  const { data: volumeDiscount } = useVolumeDiscount(selectedContract || null)

  const selectedFormula = formulas.find((f) => f.contract_id === selectedContract)

  const handleCalculate = useCallback(async () => {
    if (!selectedContract) return
    const indices = { usd_rub: fxRate, usd_rub_base: fxBase, cpi, cpi_base: cpiBase, commodity_price: commodity, commodity_base: commodityBase }
    await Promise.all([
      calcMutation.mutateAsync({ contractId: selectedContract, volumeTons: volume, marketIndices: indices }),
      sensMutation.mutateAsync({ contractId: selectedContract, volumeTons: volume, deltaPct: 10, marketIndices: indices }),
    ])
  }, [selectedContract, volume, fxRate, fxBase, cpi, cpiBase, commodity, commodityBase, calcMutation, sensMutation])

  const result = calcMutation.data
  const sensitivity = sensMutation.data
  const loading = calcMutation.isPending || sensMutation.isPending

  return (
    <div className="space-y-6">
      {/* Input Form */}
      <Card className="p-6">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">Параметры расчёта</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          <div>
            <label className="block text-xs font-medium text-neutral-500 mb-1.5">Контракт</label>
            <select
              value={selectedContract}
              onChange={(e) => setSelectedContract(e.target.value)}
              className="w-full px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
            >
              <option value="">Выберите контракт</option>
              {[...new Set(formulas.map((f) => f.contract_id))].map((cid) => {
                const f = formulas.find((x) => x.contract_id === cid)
                return (
                  <option key={cid} value={cid}>
                    {cid} — {f?.supplier_id} ({f?.formula_type})
                  </option>
                )
              })}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-neutral-500 mb-1.5">Объём, тонн</label>
            <input
              type="number"
              value={volume}
              min={1}
              onChange={(e) => setVolume(Number(e.target.value))}
              className="w-full px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-neutral-500 mb-1.5">Курс USD/RUB</label>
            <div className="flex gap-2">
              <input
                type="number"
                value={fxRate}
                onChange={(e) => setFxRate(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
                placeholder="Текущий"
              />
              <input
                type="number"
                value={fxBase}
                onChange={(e) => setFxBase(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
                placeholder="Базовый"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-neutral-500 mb-1.5">CPI (база=100)</label>
            <div className="flex gap-2">
              <input
                type="number"
                value={cpi}
                onChange={(e) => setCpi(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
                placeholder="Текущий"
              />
              <input
                type="number"
                value={cpiBase}
                onChange={(e) => setCpiBase(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
                placeholder="Базовый"
              />
            </div>
          </div>
        </div>

        {selectedFormula?.indexation?.toLowerCase().includes('сырьё') ||
         selectedFormula?.indexation?.toLowerCase().includes('lme') ||
         selectedFormula?.indexation?.toLowerCase().includes('platts') ? (
          <div className="grid grid-cols-2 gap-5 mt-4">
            <div>
              <label className="block text-xs font-medium text-neutral-500 mb-1.5">Цена сырья (текущая)</label>
              <input
                type="number"
                value={commodity}
                onChange={(e) => setCommodity(Number(e.target.value))}
                className="w-full px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-neutral-500 mb-1.5">Цена сырья (базовая при подписании)</label>
              <input
                type="number"
                value={commodityBase}
                onChange={(e) => setCommodityBase(Number(e.target.value))}
                className="w-full px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
              />
            </div>
          </div>
        ) : null}

        <Button
          onClick={handleCalculate}
          disabled={!selectedContract || loading}
          className="mt-5"
        >
          {loading ? 'Расчёт...' : 'Рассчитать'}
        </Button>
      </Card>

      {/* Results */}
      {result && (
        <div className="grid grid-cols-3 gap-6">
          {/* Price Result */}
          <Card className="col-span-1 p-6">
            <h3 className="text-sm font-medium text-neutral-500 mb-1">Итоговая цена</h3>
            <p className="text-2xl font-semibold text-slate-800 dark:text-slate-100">
              {result.final_price_ton.toLocaleString()} <span className="text-base text-neutral-400">{result.currency}/т</span>
            </p>
            <p className="text-sm text-neutral-500 mt-2">
              Стоимость партии: <span className="font-medium text-slate-700 dark:text-slate-300">{result.total_cost.toLocaleString()} {result.currency}</span>
            </p>
            <p className="text-xs text-neutral-400 mt-1">
              {result.volume_tons} тонн × {result.final_price_ton.toLocaleString()} {result.currency}
            </p>

            <div className="mt-5 space-y-2">
              <BreakdownRow label="Базовая цена" value={result.breakdown.base_price_ton} currency={result.currency} />
              <BreakdownRow label="Индексация" value={result.breakdown.indexation_adjustment} currency={result.currency} accent />
              <BreakdownRow label="Премия/Скидка" value={result.breakdown.premium_discount_amount} currency={result.currency} accent />
              <BreakdownRow label="Объёмная скидка" value={-result.breakdown.volume_discount_amount} currency={result.currency} accent />
              <BreakdownRow label="Логистика" value={result.breakdown.logistics_cost_ton} currency={result.currency} accent />
              {result.breakdown.penalty_per_day > 0 && (
                <BreakdownRow label="Штраф/день" value={result.breakdown.penalty_per_day} currency={result.currency} isPercent />
              )}
            </div>
          </Card>

          {/* Sensitivity Tornado Chart */}
          <Card className="col-span-2 p-6">
            <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-1">Sensitivity-анализ</h3>
            <p className="text-xs text-neutral-400 mb-4">Влияние ±{sensitivity?.delta_pct}% изменения параметра на цену за тонну</p>
            {sensitivity && sensitivity.results.length > 0 ? (
              <SensitivityTornado results={sensitivity.results} />
            ) : (
              <p className="text-sm text-neutral-400 text-center py-10">Нет данных для анализа</p>
            )}
          </Card>
        </div>
      )}

      {/* Volume Discount */}
      {volumeDiscount && volumeDiscount.has_discount && (
        <Card className="p-6">
          <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-1">Прогрессивная шкала скидок</h3>
          <p className="text-xs text-neutral-400 mb-4">
            Порог: {volumeDiscount.threshold_tons} тонн → скидка {volumeDiscount.discount_pct}%
          </p>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={volumeDiscount.tiers}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis dataKey="volume_tons" tick={{ fontSize: 11, fill: tickColor(dark) }} label={{ value: 'Объём, т', position: 'bottom', offset: -5, fontSize: 11, fill: tickColor(dark) }} />
              <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
              <Tooltip
                contentStyle={tooltipStyle(dark)}
                formatter={(value: number, name: string) => {
                  if (name === 'effective_price') return [`${value.toLocaleString()} ₽/т`, 'Цена']
                  if (name === 'total_savings') return [`${value.toLocaleString()} ₽`, 'Экономия']
                  return [value, name]
                }}
              />
              <Legend />
              <Bar dataKey="effective_price" name="Цена за тонну" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="total_savings" name="Экономия на партии" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>
      )}
    </div>
  )
}
