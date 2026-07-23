import { useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { useTheme } from '../../context/ThemeContext'
import { tooltipStyle, gridColor, tickColor } from '../../lib/chartTheme'
import { Card, Button, Badge } from '../../components/ui'
import { StatCard } from './shared'
import ErrorState from '../../components/shared/ErrorState'
import { usePricingFormulas, useCompareContracts } from '../../hooks'

export default function CompareTab() {
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const { data: formulasData, isError: formulasError, refetch: refetchFormulas } = usePricingFormulas()
  const formulas = formulasData?.formulas ?? []
  const [selected, setSelected] = useState<string[]>([])
  const [volume, setVolume] = useState(500)

  if (formulasError) return <ErrorState message="Не удалось загрузить формулы" onRetry={() => refetchFormulas()} />

  const compareMutation = useCompareContracts()
  const contracts = [...new Set(formulas.map((f) => f.contract_id))]

  const toggle = (cid: string) => {
    setSelected((prev) =>
      prev.includes(cid) ? prev.filter((x) => x !== cid) : [...prev, cid]
    )
  }

  const handleCompare = async () => {
    if (selected.length < 2) return
    await compareMutation.mutateAsync({ contractIds: selected, volumeTons: volume })
  }

  const result = compareMutation.data
  const loading = compareMutation.isPending

  return (
    <div className="space-y-6">
      <Card className="p-6">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">Выберите контракты для сравнения</h3>
        <div className="flex flex-wrap gap-2 mb-4">
          {contracts.map((cid) => {
            const f = formulas.find((x) => x.contract_id === cid)
            const isSelected = selected.includes(cid)
            return (
              <button
                key={cid}
                onClick={() => toggle(cid)}
                className={`px-3 py-1.5 rounded-full text-sm font-medium border transition ${
                  isSelected
                    ? 'bg-slate-800 dark:bg-slate-200 text-white dark:text-slate-800 border-slate-800 dark:border-slate-200'
                    : 'bg-white dark:bg-neutral-900 text-neutral-600 dark:text-neutral-400 border-neutral-200 dark:border-neutral-700 hover:border-slate-300 dark:hover:border-neutral-600'
                }`}
              >
                {cid} <span className="text-xs opacity-70">({f?.supplier_id})</span>
              </button>
            )
          })}
        </div>
        <div className="flex items-center gap-4">
          <div>
            <label className="block text-xs font-medium text-neutral-500 mb-1">Объём, тонн</label>
            <input
              type="number"
              value={volume}
              min={1}
              onChange={(e) => setVolume(Number(e.target.value))}
              className="w-32 px-3 py-2 bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
            />
          </div>
          <Button
            onClick={handleCompare}
            disabled={selected.length < 2 || loading}
            className="mt-5"
          >
            {loading ? 'Сравнение...' : `Сравнить (${selected.length})`}
          </Button>
        </div>
      </Card>

      {result && (
        <div className="space-y-6">
          <div className="grid grid-cols-3 gap-4">
            <StatCard label="Самый дешёвый" value={result.cheapest} accent="emerald" />
            <StatCard label="Самый дорогой" value={result.most_expensive} accent="red" />
            <StatCard label="Разброс цен" value={`${result.price_spread.toLocaleString()} ${result.currency}`} accent="amber" />
          </div>

          <Card className="p-6">
            <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">Сравнение итоговых цен</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={result.contracts}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
                <XAxis dataKey="contract_id" tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <Tooltip
                  contentStyle={tooltipStyle(dark)}
                />
                <Bar dataKey="final_price_ton" name="Цена за тонну" radius={[8, 8, 0, 0]}>
                  {result.contracts.map((entry, i) => (
                    <Cell
                      key={i}
                      fill={entry.contract_id === result.cheapest ? '#10b981' : entry.contract_id === result.most_expensive ? '#ef4444' : '#3b82f6'}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Card>

          <Card className="overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-neutral-100 dark:border-neutral-800">
                  <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Контракт</th>
                  <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Поставщик</th>
                  <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Тип</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Базовая</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Итого за тонну</th>
                  <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Стоимость партии</th>
                  <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Компоненты</th>
                </tr>
              </thead>
              <tbody>
                {result.contracts.map((c) => (
                  <tr key={c.contract_id} className="border-b border-neutral-50 dark:border-neutral-800/50 hover:bg-neutral-50 dark:hover:bg-neutral-800/30">
                    <td className="px-5 py-3 font-medium text-slate-800 dark:text-slate-200">{c.contract_id}</td>
                    <td className="px-5 py-3 text-neutral-600 dark:text-neutral-400">{c.supplier_id}</td>
                    <td className="px-5 py-3">
                      <Badge variant={c.formula_type === 'fixed' ? 'success' : c.formula_type === 'floating' ? 'warning' : 'neutral'}>
                        {c.formula_type}
                      </Badge>
                    </td>
                    <td className="px-5 py-3 text-right text-neutral-600 dark:text-neutral-400">{c.base_price.toLocaleString()} {c.currency}</td>
                    <td className="px-5 py-3 text-right font-semibold text-slate-800 dark:text-slate-200">{c.final_price_ton.toLocaleString()} {c.currency}</td>
                    <td className="px-5 py-3 text-right text-neutral-600 dark:text-neutral-400">{c.total_cost.toLocaleString()} {c.currency}</td>
                    <td className="px-5 py-3 text-xs text-neutral-500">
                      {c.components.map((comp) => `${comp.name}: ${comp.value > 0 ? '+' : ''}${comp.value.toFixed(1)}`).join(', ')}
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
