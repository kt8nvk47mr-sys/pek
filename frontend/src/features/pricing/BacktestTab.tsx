import { useState, useCallback } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { useTheme } from '../../context/ThemeContext'
import { tooltipStyle, gridColor, tickColor } from '../../lib/chartTheme'
import { Card, Button } from '../../components/ui'
import { StatCard } from './shared'
import ErrorState from '../../components/shared/ErrorState'
import { usePricingFormulas, useBacktest } from '../../hooks'

export default function BacktestTab() {
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const { data: formulasData, isError: formulasError, refetch: refetchFormulas } = usePricingFormulas()
  const formulas = formulasData?.formulas ?? []
  const [selectedContract, setSelectedContract] = useState('')
  const [volume, setVolume] = useState(500)
  const [months, setMonths] = useState(6)
  const [fxRate, setFxRate] = useState(85)
  const [fxBase, setFxBase] = useState(85)

  if (formulasError) return <ErrorState message="Не удалось загрузить формулы" onRetry={() => refetchFormulas()} />

  const backtestMutation = useBacktest()

  const handleBacktest = useCallback(async () => {
    if (!selectedContract) return
    await backtestMutation.mutateAsync({
      contractId: selectedContract,
      volumeTons: volume,
      months,
      marketIndices: { usd_rub: fxRate, usd_rub_base: fxBase },
    })
  }, [selectedContract, volume, months, fxRate, fxBase, backtestMutation])

  const result = backtestMutation.data
  const loading = backtestMutation.isPending

  return (
    <div className="space-y-6">
      {/* Input */}
      <Card className="p-6">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">Backtest формулы</h3>
        <p className="text-sm text-neutral-500 mb-4">
          Сравнение расчётной цены по формуле с рыночными ценами за N месяцев
        </p>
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
                return <option key={cid} value={cid}>{cid} — {f?.supplier_id}</option>
              })}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-neutral-500 mb-1.5">Объём, тонн</label>
            <input type="number" value={volume} min={1} onChange={(e) => setVolume(Number(e.target.value))}
              className="w-full px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300" />
          </div>
          <div>
            <label className="block text-xs font-medium text-neutral-500 mb-1.5">Период, мес.</label>
            <input type="number" value={months} min={1} max={24} onChange={(e) => setMonths(Number(e.target.value))}
              className="w-full px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300" />
          </div>
          <div>
            <label className="block text-xs font-medium text-neutral-500 mb-1.5">Курс USD/RUB</label>
            <div className="flex gap-2">
              <input type="number" value={fxRate} onChange={(e) => setFxRate(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300" placeholder="Текущий" />
              <input type="number" value={fxBase} onChange={(e) => setFxBase(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300" placeholder="Базовый" />
            </div>
          </div>
        </div>
        <Button
          onClick={handleBacktest}
          disabled={!selectedContract || loading}
          className="mt-5"
        >
          {loading ? 'Загрузка...' : 'Запустить backtest'}
        </Button>
      </Card>

      {/* Results */}
      {result && (
        <div className="space-y-6">
          {/* Summary Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard label="Ср. цена по формуле" value={`${result.summary.avg_formula_price.toLocaleString()} ₽`} accent="blue" />
            <StatCard label="Ср. рыночная цена" value={`${result.summary.avg_market_price.toLocaleString()} ₽`} accent="amber" />
            <StatCard
              label="Разница"
              value={`${result.summary.avg_diff_rub > 0 ? '+' : ''}${result.summary.avg_diff_rub.toLocaleString()} ₽ (${result.summary.avg_diff_pct > 0 ? '+' : ''}${result.summary.avg_diff_pct}%)`}
              accent={result.summary.avg_diff_rub > 0 ? 'red' : 'emerald'}
            />
            <StatCard
              label="Экономия при фиксации"
              value={`${result.summary.total_savings_if_fixed.toLocaleString()} ₽`}
              accent={result.summary.total_savings_if_fixed > 0 ? 'emerald' : 'red'}
            />
          </div>

          {/* Chart */}
          <Card className="p-6">
            <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">Формула vs Рыночная vs Экспортный паритет</h3>
            <ResponsiveContainer width="100%" height={350}>
              <LineChart data={result.monthly}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
                <XAxis dataKey="period" tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <Tooltip
                  contentStyle={tooltipStyle(dark)}
                  formatter={(value: number, name: string) => {
                    if (name === 'formula_price') return [`${value.toLocaleString()} ₽`, 'По формуле']
                    if (name === 'market_price') return [`${value.toLocaleString()} ₽`, 'Рыночная']
                    if (name === 'export_parity') return [`${value.toLocaleString()} ₽`, 'Экспортный паритет']
                    return [value, name]
                  }}
                />
                <Legend formatter={(value) => {
                  if (value === 'formula_price') return 'По формуле'
                  if (value === 'market_price') return 'Рыночная'
                  if (value === 'export_parity') return 'Экспортный паритет'
                  return value
                }} />
                <Line type="monotone" dataKey="formula_price" stroke="#3b82f6" strokeWidth={2} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="market_price" stroke="#f59e0b" strokeWidth={2} dot={{ r: 4 }} strokeDasharray="5 5" />
                <Line type="monotone" dataKey="export_parity" stroke="#10b981" strokeWidth={2} dot={{ r: 4 }} strokeDasharray="10 5" />
              </LineChart>
            </ResponsiveContainer>
          </Card>

          {/* Monthly Table */}
          <Card className="overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-neutral-100 dark:border-neutral-800">
                  <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Месяц</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Цена по формуле</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Рыночная цена</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Экспортный паритет</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Разница, ₽</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Разница, %</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Экономия при фиксации</th>
                </tr>
              </thead>
              <tbody>
                {result.monthly.map((m) => (
                  <tr key={m.period} className="border-b border-neutral-50 dark:border-neutral-800/50 hover:bg-neutral-50 dark:hover:bg-neutral-800/30">
                    <td className="px-5 py-3 font-medium text-slate-800 dark:text-slate-200">{m.period}</td>
                    <td className="px-5 py-3 text-right text-blue-600 font-medium">{m.formula_price.toLocaleString()} ₽</td>
                    <td className="px-5 py-3 text-right text-amber-600 font-medium">{m.market_price.toLocaleString()} ₽</td>
                    <td className="px-5 py-3 text-right text-emerald-600 font-medium">{(m.export_parity || 0).toLocaleString()} ₽</td>
                    <td className={`px-5 py-3 text-right font-medium ${m.diff_rub > 0 ? 'text-red-500' : 'text-emerald-600'}`}>
                      {m.diff_rub > 0 ? '+' : ''}{m.diff_rub.toLocaleString()} ₽
                    </td>
                    <td className={`px-5 py-3 text-right font-medium ${m.diff_pct > 0 ? 'text-red-500' : 'text-emerald-600'}`}>
                      {m.diff_pct > 0 ? '+' : ''}{m.diff_pct}%
                    </td>
                    <td className={`px-5 py-3 text-right font-medium ${m.savings_if_fixed > 0 ? 'text-emerald-600' : 'text-neutral-400'}`}>
                      {m.savings_if_fixed > 0 ? `+${m.savings_if_fixed.toLocaleString()} ₽` : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Card>
        </div>
      )}
    </div>
  )
}
