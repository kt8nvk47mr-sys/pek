import {
  BarChart, Bar, Treemap,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, ReferenceLine, Cell
} from 'recharts'
import { useTheme } from '../context/ThemeContext'
import { tooltipStyle, tickColor, gridColor } from '../lib/chartTheme'
import { Card } from './ui'
import KPICard from './KPICard'
import { useBudget, useBudgetTreemap } from '../hooks'
import type { BudgetQuarter } from '../api/types'
import { FileText, Banknote, TrendingUp, Target, ArrowUpDown, ArrowUp, ArrowDown } from 'lucide-react'
import Pagination from './Pagination'
import { useState } from 'react'
import ErrorState from './shared/ErrorState'
import { PAGE_SIZE } from '../lib/constants'

function fmt(n: number): string {
  if (Math.abs(n) >= 1e9) return `${(n / 1e9).toFixed(1)} млрд ₽`
  if (Math.abs(n) >= 1e6) return `${(n / 1e6).toFixed(1)} млн ₽`
  return `${n.toLocaleString()} ₽`
}

const KPI_COLORS = ['blue', 'emerald', 'red', 'amber'] as const

function TreemapContent({ x, y, width, height, name, category, dark }: {
  x?: number; y?: number; width?: number; height?: number;
  name?: string; category?: string; dark: boolean
}) {
  if (!width || !height || width < 40 || height < 24) return null
  const isKup = category?.includes('КУП')
  const bg = isKup ? 'rgba(245,158,11,0.15)' : 'rgba(59,130,246,0.12)'
  return (
    <g>
      <rect x={x} y={y} width={width} height={height} fill={bg} stroke={dark ? '#334155' : '#e2e8f0'} rx={4} />
      {width > 60 && height > 30 && (
        <text x={x! + width / 2} y={y! + height / 2} textAnchor="middle" dominantBaseline="central"
          className="fill-slate-700 dark:fill-slate-300 text-[10px] font-medium pointer-events-none">
          {name}
        </text>
      )}
    </g>
  )
}

type SortKey = 'quarter' | 'category' | 'plant' | 'planned_amount' | 'fact_amount' | 'amount_deviation' | 'amount_deviation_pct'
type SortDir = 'asc' | 'desc'

function SortIcon({ col, sortKey, sortDir }: { col: SortKey; sortKey: SortKey; sortDir: SortDir }) {
  if (sortKey !== col) return <ArrowUpDown size={12} className="opacity-30" />
  return sortDir === 'asc' ? <ArrowUp size={12} /> : <ArrowDown size={12} />
}

export default function Budget() {
  const [page, setPage] = useState(1)
  const [sortKey, setSortKey] = useState<SortKey>('quarter')
  const [sortDir, setSortDir] = useState<SortDir>('asc')
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const { data, isLoading, isError } = useBudget(new Date().getFullYear())
  const { data: treemapData = [] } = useBudgetTreemap(new Date().getFullYear())

  const handleSort = (key: SortKey) => {
    if (sortKey === key) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortKey(key)
      setSortDir('asc')
    }
  }

  if (isLoading || !data) {
    return (
      <div className="p-8 flex items-center justify-center h-64">
        <div className="w-8 h-8 border-4 border-slate-200 border-t-slate-800 rounded-full animate-spin" />
      </div>
    )
  }

  if (isError) {
    return (
      <div className="p-8">
        <ErrorState message="Не удалось загрузить данные бюджета" />
      </div>
    )
  }

  const qData: BudgetQuarter[] = data.quarterly_summary.filter((q: BudgetQuarter) => q.quarter !== 'ALL')

  return (
    <div className="p-6 sm:p-8 animate-[fadeIn_0.4s_ease-out]">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-lg font-semibold text-slate-800 dark:text-slate-100 flex items-center gap-2">
          <FileText className="w-5 h-5 text-slate-400" />
          Бюджет vs Факт
        </h1>
        <p className="text-sm text-neutral-500 mt-1">Сравнение плановых и фактических затрат за {data.year}</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-5 mb-8">
        <KPICard title="Бюджет" value={fmt(data.total_planned)} icon={FileText} color={KPI_COLORS[0]} />
        <KPICard title="Факт" value={fmt(data.total_fact)} icon={Banknote} color={KPI_COLORS[1]} />
        <KPICard
          title="Отклонение"
          value={fmt(data.total_deviation)}
          icon={TrendingUp}
          color={data.total_deviation > 0 ? KPI_COLORS[2] : KPI_COLORS[1]}
        />
        <KPICard
          title="Исполнение"
          value={`${data.total_planned ? Math.round(data.total_fact / data.total_planned * 100) : 0}%`}
          icon={Target}
          color={KPI_COLORS[3]}
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Plan vs Fact by quarter */}
        <Card className="p-5">
          <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-1">План vs Факт по кварталам</h3>
          <p className="text-xs text-neutral-500 mb-4">млн ₽</p>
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
        </Card>

        {/* Deviation trend */}
        <Card className="p-5">
          <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-1">Отклонение по кварталам</h3>
          <p className="text-xs text-neutral-500 mb-4">% от бюджета</p>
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
        </Card>
      </div>

      {/* V2: Treemap */}
      {treemapData.length > 0 && (
        <Card className="p-5 mb-6">
          <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-1">Структура расходов</h3>
          <p className="text-xs text-neutral-500 mb-4">Площадь = плановый бюджет</p>
          <ResponsiveContainer width="100%" height={300}>
            <Treemap
              data={treemapData}
              dataKey="size"
              nameKey="name"
              stroke={dark ? '#1e293b' : '#fff'}
              content={<TreemapContent dark={dark} />}
            />
          </ResponsiveContainer>
        </Card>
      )}

      {/* Details table */}
      {(() => {
        const sorted = [...data.details].sort((a, b) => {
          const av: unknown = a[sortKey]
          const bv: unknown = b[sortKey]
          if (av == null) return 1
          if (bv == null) return -1
          const cmp = typeof av === 'number' && typeof bv === 'number'
            ? av - bv
            : String(av).localeCompare(String(bv))
          return sortDir === 'asc' ? cmp : -cmp
        })
        const total = sorted.length
        const paged = sorted.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)
        return (
      <Card className="overflow-hidden">
        <div className="px-5 py-4 border-b border-neutral-100 dark:border-neutral-800">
          <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100">Детализация по статьям</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <caption className="sr-only">Детализация бюджета</caption>
            <thead>
              <tr className="border-b border-neutral-100 dark:border-neutral-800">
                {([
                  ['quarter', 'Квартал', 'text-left'],
                  ['category', 'Категория', 'text-left'],
                  ['plant', 'Площадка', 'text-left'],
                  ['planned_amount', 'Бюджет', 'text-right'],
                  ['fact_amount', 'Факт', 'text-right'],
                  ['amount_deviation', 'Отклонение', 'text-right'],
                  ['amount_deviation_pct', '%', 'text-right'],
                ] as const).map(([key, label, align]) => (
                  <th
                    key={key}
                    onClick={() => handleSort(key)}
                    aria-sort={sortKey === key ? (sortDir === 'asc' ? 'ascending' : 'descending') : 'none'}
                    className={`px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider cursor-pointer hover:text-slate-700 dark:hover:text-slate-300 select-none transition-colors ${align}`}
                  >
                    <span className="inline-flex items-center gap-1">
                      {label} <SortIcon col={key} sortKey={sortKey} sortDir={sortDir} />
                    </span>
                  </th>
                ))}
                <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Примечание</th>
              </tr>
            </thead>
            <tbody>
              {paged.map((d, i) => (
                <tr key={i} className="border-b border-neutral-50 dark:border-neutral-800/50 hover:bg-neutral-50 dark:hover:bg-neutral-800/30 transition-colors">
                  <td className="px-5 py-3 font-medium text-slate-800 dark:text-slate-200">{d.quarter}</td>
                  <td className="px-5 py-3">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                      d.category.includes('КУП')
                        ? 'bg-amber-50 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400'
                        : 'bg-neutral-100 dark:bg-neutral-800 text-neutral-600 dark:text-neutral-400'
                    }`}>
                      {d.category}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-neutral-600 dark:text-neutral-400">{d.plant}</td>
                  <td className="px-5 py-3 text-right text-slate-800 dark:text-slate-200">{fmt(d.planned_amount)}</td>
                  <td className="px-5 py-3 text-right text-slate-800 dark:text-slate-200">
                    {d.fact_amount > 0 ? fmt(d.fact_amount) : '—'}
                  </td>
                  <td className={`px-5 py-3 text-right font-medium ${
                    d.amount_deviation > 0 ? 'text-red-500' : d.amount_deviation < 0 ? 'text-emerald-600' : 'text-neutral-400'
                  }`}>
                    {d.amount_deviation !== 0 ? fmt(d.amount_deviation) : '—'}
                  </td>
                  <td className={`px-5 py-3 text-right font-medium ${
                    d.amount_deviation_pct > 0 ? 'text-red-500' : d.amount_deviation_pct < 0 ? 'text-emerald-600' : 'text-neutral-400'
                  }`}>
                    {d.amount_deviation_pct !== 0 ? `${d.amount_deviation_pct > 0 ? '+' : ''}${d.amount_deviation_pct}%` : '—'}
                  </td>
                  <td className="px-5 py-3 text-xs text-neutral-500 max-w-[200px] truncate">
                    {d.notes || '—'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="px-5">
          <Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />
        </div>
      </Card>
        )
      })()}
    </div>
  )
}
