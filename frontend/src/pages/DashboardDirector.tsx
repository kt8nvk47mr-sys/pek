import { PieChart as PieIcon, TrendingUp, DollarSign } from 'lucide-react'
import {
  PieChart, Pie, Cell,
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts'
import { Card, PageHeader } from '../components/ui'
import ChartCard from '../components/shared/ChartCard'
import ErrorState from '../components/shared/ErrorState'
import { useDirectorDashboard } from '../hooks'
import { useTheme } from '../context/ThemeContext'
import { tooltipStyle, tickColor, gridColor } from '../lib/chartTheme'

const PIE_COLORS = ['#2563EB', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#06B6D4', '#84CC16']

export default function DashboardDirector() {
  const { data, isLoading, isError } = useDirectorDashboard()
  const { theme } = useTheme()
  const dark = theme === 'dark'

  if (isError) {
    return (
      <div className="p-4 sm:p-8">
        <ErrorState message="Не удалось загрузить дашборд директора" />
      </div>
    )
  }

  const costBreakdown = data?.cost_breakdown ?? []
  const annualTrend = data?.annual_trend ?? []
  const roi = data?.roi?.[0]

  const totalCost = costBreakdown.reduce((sum, item) => sum + Number(item.total), 0)
  const roiPct = roi && roi.raw_material_cost > 0
    ? ((roi.estimated_revenue - roi.raw_material_cost) / roi.raw_material_cost * 100).toFixed(1)
    : null

  return (
    <div className="p-4 sm:p-8">
      <PageHeader
        title="Панель директора"
        description="Стратегическая аналитика: структура затрат, тренды, ROI"
      />

      {/* Summary cards */}
      <div className="grid grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-blue-500" />
            <PieIcon className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-neutral-900 dark:text-neutral-50">
            {isLoading ? '—' : `${(totalCost / 1_000_000).toFixed(1)}M ₽`}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            Суммарные затраты
          </p>
        </div>

        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-emerald-500" />
            <TrendingUp className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-neutral-900 dark:text-neutral-50">
            {isLoading ? '—' : annualTrend.length}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            Месяцев данных
          </p>
        </div>

        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-amber-500" />
            <DollarSign className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className={`text-2xl font-bold tracking-tight ${roiPct && Number(roiPct) < 0 ? 'text-red-600 dark:text-red-400' : 'text-emerald-600 dark:text-emerald-400'}`}>
            {isLoading ? '—' : roiPct ? `${roiPct}%` : '—'}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            ROI за 12 мес.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Cost breakdown pie chart */}
        <ChartCard title="Структура затрат" subtitle="По типам материалов" loading={isLoading}>
          {costBreakdown.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={costBreakdown}
                  dataKey="total"
                  nameKey="material_grade"
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  label={({ material_grade, percent }) => `${material_grade} ${(percent * 100).toFixed(0)}%`}
                  labelLine={false}
                >
                  {costBreakdown.map((_, i) => (
                    <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={tooltipStyle(dark)}
                  formatter={(value: number) => `${Number(value).toLocaleString()} ₽`}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-neutral-500 dark:text-neutral-400 text-center py-12">
              Нет данных о структуре затрат
            </p>
          )}
        </ChartCard>

        {/* Annual trend line chart */}
        <ChartCard title="Тренд затрат" subtitle="Помесячная динамика за 12 месяцев" loading={isLoading}>
          {annualTrend.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={annualTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
                <XAxis dataKey="month" tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} tickFormatter={(v) => `${(v / 1_000_000).toFixed(0)}M`} />
                <Tooltip contentStyle={tooltipStyle(dark)} formatter={(value: number) => `${Number(value).toLocaleString()} ₽`} />
                <Line
                  type="monotone"
                  dataKey="total"
                  stroke="#2563EB"
                  strokeWidth={2}
                  dot={{ fill: '#2563EB', strokeWidth: 0, r: 3 }}
                  activeDot={{ r: 5, strokeWidth: 0 }}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-neutral-500 dark:text-neutral-400 text-center py-12">
              Нет данных о тренде затрат
            </p>
          )}
        </ChartCard>
      </div>

      {/* ROI detail card */}
      {roi && (
        <section className="mb-8">
          <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-50 mb-4">
            ROI за последние 12 месяцев
          </h2>
          <Card className="p-6">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400 mb-1">
                  Стоимость сырья
                </p>
                <p className="text-xl font-bold text-zinc-900 dark:text-zinc-50">
                  {Number(roi.raw_material_cost).toLocaleString()} ₽
                </p>
              </div>
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400 mb-1">
                  Расчётная выручка
                </p>
                <p className="text-xl font-bold text-emerald-600 dark:text-emerald-400">
                  {Number(roi.estimated_revenue).toLocaleString()} ₽
                </p>
              </div>
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400 mb-1">
                  ROI
                </p>
                <p className={`text-xl font-bold ${roiPct && Number(roiPct) < 0 ? 'text-red-600 dark:text-red-400' : 'text-emerald-600 dark:text-emerald-400'}`}>
                  {roiPct ? `${roiPct}%` : '—'}
                </p>
              </div>
            </div>
          </Card>
        </section>
      )}
    </div>
  )
}
