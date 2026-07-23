import {
  BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, ReferenceLine, Cell
} from 'recharts'
import { useTheme } from '../context/ThemeContext'
import { tooltipStyle, tickColor, gridColor } from '../lib/chartTheme'
import { Card, PageHeader, DataTable, type Column } from '../components/ui'
import KPICard from '../components/KPICard'
import { useBudget } from '../hooks'
import type { BudgetQuarter } from '../api/types'
import { FileText, Banknote, TrendingUp, Target } from 'lucide-react'
import Pagination from '../components/Pagination'
import { useState } from 'react'
import ErrorState from '../components/shared/ErrorState'
import { PAGE_SIZE } from '../lib/constants'

function fmt(n: number): string {
  if (Math.abs(n) >= 1e9) return `${(n / 1e9).toFixed(1)} млрд ₽`
  if (Math.abs(n) >= 1e6) return `${(n / 1e6).toFixed(1)} млн ₽`
  return `${n.toLocaleString()} ₽`
}

const KPI_COLORS = ['blue', 'emerald', 'red', 'amber'] as const

export default function Budget() {
  const [page, setPage] = useState(1)
  const [sortKey, setSortKey] = useState<string>('quarter')
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc')
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const { data, isLoading, isError } = useBudget(new Date().getFullYear())

  const handleSort = (key: string) => {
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
        <div className="w-8 h-8 border-4 border-zinc-200 border-t-zinc-800 rounded-full animate-spin" />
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

  const sorted = [...data.details].sort((a, b) => {
    const av: unknown = a[sortKey as keyof typeof a]
    const bv: unknown = b[sortKey as keyof typeof b]
    if (av == null) return 1
    if (bv == null) return -1
    const cmp = typeof av === 'number' && typeof bv === 'number'
      ? av - bv
      : String(av).localeCompare(String(bv))
    return sortDir === 'asc' ? cmp : -cmp
  })
  const total = sorted.length
  const paged = sorted.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)

  const columns: Column<Record<string, unknown>>[] = [
    {
      key: 'quarter',
      label: 'Квартал',
      sortable: true,
      render: (item) => <span className="font-medium text-zinc-800 dark:text-zinc-200">{String(item.quarter)}</span>,
    },
    {
      key: 'category',
      label: 'Категория',
      sortable: true,
      render: (item) => (
        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
          String(item.category).includes('КУП')
            ? 'bg-amber-50 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400'
            : 'bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400'
        }`}>
          {String(item.category)}
        </span>
      ),
    },
    {
      key: 'plant',
      label: 'Площадка',
      sortable: true,
      render: (item) => <span className="text-zinc-600 dark:text-zinc-400">{String(item.plant)}</span>,
    },
    {
      key: 'planned_amount',
      label: 'Бюджет',
      align: 'right',
      sortable: true,
      render: (item) => <span className="text-zinc-800 dark:text-zinc-200">{fmt(Number(item.planned_amount))}</span>,
    },
    {
      key: 'fact_amount',
      label: 'Факт',
      align: 'right',
      sortable: true,
      render: (item) => <span className="text-zinc-800 dark:text-zinc-200">{Number(item.fact_amount) > 0 ? fmt(Number(item.fact_amount)) : '—'}</span>,
    },
    {
      key: 'amount_deviation',
      label: 'Отклонение',
      align: 'right',
      sortable: true,
      render: (item) => {
        const val = Number(item.amount_deviation)
        return (
          <span className={`font-medium ${val > 0 ? 'text-red-500' : val < 0 ? 'text-emerald-600' : 'text-zinc-400'}`}>
            {val !== 0 ? fmt(val) : '—'}
          </span>
        )
      },
    },
    {
      key: 'amount_deviation_pct',
      label: '%',
      align: 'right',
      sortable: true,
      render: (item) => {
        const val = Number(item.amount_deviation_pct)
        return (
          <span className={`font-medium ${val > 0 ? 'text-red-500' : val < 0 ? 'text-emerald-600' : 'text-zinc-400'}`}>
            {val !== 0 ? `${val > 0 ? '+' : ''}${val}%` : '—'}
          </span>
        )
      },
    },
    {
      key: 'notes',
      label: 'Примечание',
      render: (item) => <span className="text-xs text-zinc-500 max-w-[200px] truncate">{String(item.notes || '—')}</span>,
    },
  ]

  return (
    <div className="p-6 sm:p-8">
      <PageHeader
        title="Бюджет vs Факт"
        description={`Сравнение плановых и фактических затрат за ${data.year}`}
      />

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

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <Card className="p-5">
          <h3 className="text-sm font-semibold text-zinc-800 dark:text-zinc-100 mb-1">План vs Факт по кварталам</h3>
          <p className="text-xs text-zinc-500 mb-4">млн ₽</p>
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

        <Card className="p-5">
          <h3 className="text-sm font-semibold text-zinc-800 dark:text-zinc-100 mb-1">Отклонение по кварталам</h3>
          <p className="text-xs text-zinc-500 mb-4">% от бюджета</p>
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

      <Card className="overflow-hidden">
        <DataTable
          columns={columns}
          data={paged as unknown as Record<string, unknown>[]}
          sortKey={sortKey}
          sortDir={sortDir}
          onSort={handleSort}
          emptyMessage="Нет данных бюджета"
          footer={<Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />}
        />
      </Card>
    </div>
  )
}
