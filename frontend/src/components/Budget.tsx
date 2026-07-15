import { useEffect, useState } from 'react'
import {
  BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, ReferenceLine, Cell
} from 'recharts'
import { getBudget } from '../api/client'
import { useTheme } from '../context/ThemeContext'
import { tooltipStyle, tickColor, gridColor } from '../utils/theme'
import KPICard from './KPICard'
import type { BudgetResult, BudgetQuarter } from '../types'

function fmt(n: number): string {
  if (Math.abs(n) >= 1e9) return `${(n / 1e9).toFixed(1)} млрд ₽`
  if (Math.abs(n) >= 1e6) return `${(n / 1e6).toFixed(1)} млн ₽`
  return `${n.toLocaleString()} ₽`
}

export default function Budget() {
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const [data, setData] = useState<BudgetResult | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getBudget(2025).then((res) => {
      setData(res)
      setLoading(false)
    })
  }, [])

  if (loading || !data) {
    return (
      <div className="p-8 flex items-center justify-center h-64">
        <div className="w-8 h-8 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin" />
      </div>
    )
  }

  const qData: BudgetQuarter[] = data.quarterly_summary.filter((q: BudgetQuarter) => q.quarter !== 'ALL')

  return (
    <div className="p-4 sm:p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 dark:text-slate-100">Бюджет vs Факт</h1>
        <p className="text-slate-500 dark:text-slate-400 mt-1">Сравнение плановых и фактических затрат за {data.year}</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-5 mb-8">
        <KPICard
          title="Бюджет"
          value={fmt(data.total_planned)}
          icon="📋"
          color="blue"
        />
        <KPICard
          title="Факт"
          value={fmt(data.total_fact)}
          icon="💰"
          color="emerald"
        />
        <KPICard
          title="Отклонение"
          value={fmt(data.total_deviation)}
          icon={data.total_deviation > 0 ? '📈' : '📉'}
          color={data.total_deviation > 0 ? 'red' : 'emerald'}
          subtitle={`${data.total_deviation_pct > 0 ? '+' : ''}${data.total_deviation_pct}%`}
        />
        <KPICard
          title="Исполнение"
          value={`${Math.round(data.total_fact / data.total_planned * 100)}%`}
          icon="🎯"
          color="amber"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Plan vs Fact by quarter */}
        <div className="bg-white dark:bg-slate-800 rounded-2xl p-5 shadow-sm border border-slate-100 dark:border-slate-700">
          <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100 mb-1">План vs Факт по кварталам</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">млн ₽</p>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={qData}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis dataKey="quarter" tick={{ fontSize: 12, fill: tickColor(dark) }} />
              <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} tickFormatter={(v) => `${(v / 1e6).toFixed(0)}`} />
              <Tooltip
                contentStyle={tooltipStyle(dark)}
                formatter={(value: number) => [fmt(value), '']}
              />
              <Legend />
              <Bar dataKey="planned" name="Бюджет" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="fact" name="Факт" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Deviation trend */}
        <div className="bg-white dark:bg-slate-800 rounded-2xl p-5 shadow-sm border border-slate-100 dark:border-slate-700">
          <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100 mb-1">Отклонение по кварталам</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">% от бюджета</p>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={qData}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis dataKey="quarter" tick={{ fontSize: 12, fill: tickColor(dark) }} />
              <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
              <Tooltip
                contentStyle={tooltipStyle(dark)}
                formatter={(value: number) => [`${value > 0 ? '+' : ''}${value}%`, '']}
              />
              <ReferenceLine y={0} stroke={tickColor(dark)} strokeWidth={1.5} />
              <Bar dataKey="deviation_pct" name="Отклонение %" radius={[4, 4, 0, 0]}>
                {qData.map((entry, i) => (
                  <Cell key={i} fill={entry.deviation_pct > 0 ? '#ef4444' : '#10b981'} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Details table */}
      <div className="bg-white dark:bg-slate-800 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700 overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 dark:border-slate-700">
          <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100">Детализация по статьям</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-slate-50 dark:bg-slate-700/50 border-b border-slate-200 dark:border-slate-600">
                <th className="text-left px-5 py-3 font-medium text-slate-600 dark:text-slate-300">Квартал</th>
                <th className="text-left px-5 py-3 font-medium text-slate-600 dark:text-slate-300">Категория</th>
                <th className="text-left px-5 py-3 font-medium text-slate-600 dark:text-slate-300">Площадка</th>
                <th className="text-right px-5 py-3 font-medium text-slate-600 dark:text-slate-300">Бюджет</th>
                <th className="text-right px-5 py-3 font-medium text-slate-600 dark:text-slate-300">Факт</th>
                <th className="text-right px-5 py-3 font-medium text-slate-600 dark:text-slate-300">Отклонение</th>
                <th className="text-right px-5 py-3 font-medium text-slate-600 dark:text-slate-300">%</th>
                <th className="text-left px-5 py-3 font-medium text-slate-600 dark:text-slate-300">Примечание</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
              {data.details.map((d, i) => (
                <tr key={i} className="hover:bg-slate-50 dark:hover:bg-slate-700/50">
                  <td className="px-5 py-3 font-medium text-slate-800 dark:text-slate-200">{d.quarter}</td>
                  <td className="px-5 py-3">
                    <span className={`px-2 py-1 rounded-md text-xs font-medium ${
                      d.category.includes('КУП')
                        ? 'bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400'
                        : 'bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-400'
                    }`}>
                      {d.category}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-slate-600 dark:text-slate-400">{d.plant}</td>
                  <td className="px-5 py-3 text-right text-slate-800 dark:text-slate-200">{fmt(d.planned_amount)}</td>
                  <td className="px-5 py-3 text-right text-slate-800 dark:text-slate-200">
                    {d.fact_amount > 0 ? fmt(d.fact_amount) : '—'}
                  </td>
                  <td className={`px-5 py-3 text-right font-medium ${
                    d.amount_deviation > 0 ? 'text-red-500' : d.amount_deviation < 0 ? 'text-emerald-600' : 'text-slate-400'
                  }`}>
                    {d.amount_deviation !== 0 ? fmt(d.amount_deviation) : '—'}
                  </td>
                  <td className={`px-5 py-3 text-right font-medium ${
                    d.amount_deviation_pct > 0 ? 'text-red-500' : d.amount_deviation_pct < 0 ? 'text-emerald-600' : 'text-slate-400'
                  }`}>
                    {d.amount_deviation_pct !== 0 ? `${d.amount_deviation_pct > 0 ? '+' : ''}${d.amount_deviation_pct}%` : '—'}
                  </td>
                  <td className="px-5 py-3 text-xs text-slate-500 dark:text-slate-400 max-w-[200px] truncate">
                    {d.notes || '—'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
