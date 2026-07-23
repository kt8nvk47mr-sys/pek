import { useState } from 'react'
import { Card, Badge } from '../../components/ui'
import { typeLabels, Loader } from './shared'
import ErrorState from '../../components/shared/ErrorState'
import { usePricingFormulas } from '../../hooks'
import type { PricingFormula } from '../../api/types'

export default function FormulasTab({ onShowDetail }: { onShowDetail: (id: string) => void }) {
  const { data, isLoading, isError, refetch } = usePricingFormulas()
  const formulas = data?.formulas ?? []
  const [filter, setFilter] = useState<string>('all')
  const [supplierFilter, setSupplierFilter] = useState<string>('all')

  const suppliers = [...new Set(formulas.map((f) => f.supplier_id))]

  const filtered = formulas.filter((f) => {
    if (filter !== 'all' && f.formula_type !== filter) return false
    if (supplierFilter !== 'all' && f.supplier_id !== supplierFilter) return false
    return true
  })

  const grouped = filtered.reduce<Record<string, PricingFormula[]>>((acc, f) => {
    ;(acc[f.supplier_id] ??= []).push(f)
    return acc
  }, {})

  if (isLoading) return <Loader />
  if (isError) return <ErrorState onRetry={() => refetch()} />

  return (
    <div className="space-y-6">
      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <span className="text-sm text-neutral-500">Тип:</span>
        {['all', 'fixed', 'floating', 'hybrid'].map((t) => (
          <button
            key={t}
            onClick={() => setFilter(t)}
            className={`px-3 py-1.5 rounded-full text-xs font-medium transition ${
              filter === t
                ? 'bg-slate-800 dark:bg-slate-200 text-white dark:text-slate-800'
                : 'bg-neutral-100 dark:bg-neutral-800 text-neutral-600 dark:text-neutral-400 hover:bg-neutral-200 dark:hover:bg-neutral-700'
            }`}
          >
            {t === 'all' ? 'Все' : typeLabels[t]}
          </button>
        ))}
        <span className="text-neutral-300 dark:text-neutral-600 mx-1">|</span>
        <span className="text-sm text-neutral-500">Поставщик:</span>
        <select
          value={supplierFilter}
          onChange={(e) => setSupplierFilter(e.target.value)}
          className="px-3 py-1.5 rounded-full text-xs font-medium bg-neutral-100 dark:bg-neutral-800 text-neutral-600 dark:text-neutral-400 border-0 focus:ring-2 focus:ring-slate-300 dark:[&>option]:bg-neutral-800 dark:[&>option]:text-neutral-400"
          aria-label="Фильтр по поставщику"
        >
          <option value="all">Все поставщики</option>
          {suppliers.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <span className="text-xs text-neutral-400 ml-auto">{filtered.length} формул</span>
      </div>

      {/* Grouped by supplier */}
      {Object.entries(grouped).map(([supplier, items]) => (
        <div key={supplier} className="space-y-3">
          <div className="flex items-center gap-2">
            <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-300">{supplier}</h3>
            <span className="text-xs text-neutral-400">({items.length})</span>
          </div>
          <Card className="overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-neutral-100 dark:border-neutral-800">
                    <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Контракт</th>
                    <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Тип</th>
                    <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Базовая цена</th>
                    <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Индексация</th>
                    <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Премия/Скидка</th>
                    <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Логистика</th>
                    <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Штраф/день</th>
                    <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Действует</th>
                    <th className="px-5 py-3"></th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((f) => (
                    <tr key={f.formula_id} className="border-b border-neutral-50 dark:border-neutral-800/50 hover:bg-neutral-50 dark:hover:bg-neutral-800/30 transition-colors">
                      <td className="px-5 py-3 font-medium text-slate-800 dark:text-slate-200">{f.contract_id}</td>
                      <td className="px-5 py-3">
                        <Badge variant={f.formula_type === 'fixed' ? 'success' : f.formula_type === 'floating' ? 'warning' : 'neutral'}>
                          {typeLabels[f.formula_type]}
                        </Badge>
                      </td>
                      <td className="px-5 py-3 text-right font-medium text-slate-800 dark:text-slate-200">
                        {f.base_price.toLocaleString()} {f.currency}
                      </td>
                      <td className="px-5 py-3 text-xs text-neutral-500 max-w-[180px] truncate">
                        {f.indexation || '—'}
                      </td>
                      <td className={`px-5 py-3 text-right font-medium ${
                        (f.premium_discount ?? 0) < 0 ? 'text-emerald-600' : (f.premium_discount ?? 0) > 0 ? 'text-red-500' : 'text-neutral-400'
                      }`}>
                        {f.premium_discount != null ? `${f.premium_discount > 0 ? '+' : ''}${f.premium_discount}%` : '—'}
                      </td>
                      <td className="px-5 py-3 text-right text-neutral-600">
                        {f.logistics_cost_per_ton ? `${f.logistics_cost_per_ton.toLocaleString()} ₽` : '—'}
                      </td>
                      <td className="px-5 py-3 text-right text-neutral-600">
                        {f.penalty_per_day_pct ? `${f.penalty_per_day_pct}%` : '—'}
                      </td>
                      <td className="px-5 py-3 text-xs text-neutral-500">
                        {f.valid_from && f.valid_to
                          ? `${f.valid_from} — ${f.valid_to}`
                          : '—'}
                      </td>
                      <td className="px-5 py-3">
                        <button
                          onClick={() => onShowDetail(f.formula_id)}
                          className="text-xs text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-100 font-medium"
                        >
                          Детали
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </div>
      ))}
    </div>
  )
}
