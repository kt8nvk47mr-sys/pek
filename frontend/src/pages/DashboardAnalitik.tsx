import { TrendingUp, BarChart3, Package } from 'lucide-react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from 'recharts'
import { Card, PageHeader, DataTable, type Column } from '../components/ui'
import ChartCard from '../components/shared/ChartCard'
import ErrorState from '../components/shared/ErrorState'
import { useAnalitikDashboard } from '../hooks'
import { useTheme } from '../context/ThemeContext'
import { tooltipStyle, tickColor, gridColor } from '../lib/chartTheme'
import type { AnalitikSupplierComparison } from '../api/types'

export default function DashboardAnalitik() {
  const { data, isLoading, isError } = useAnalitikDashboard()
  const { theme } = useTheme()
  const dark = theme === 'dark'

  if (isError) {
    return (
      <div className="p-4 sm:p-8">
        <ErrorState message="Не удалось загрузить аналитический дашборд" />
      </div>
    )
  }

  const priceTrends = data?.price_trends ?? []
  const supplierComparison = data?.supplier_comparison ?? []
  const materialSummary = data?.material_summary ?? []

  // Group price trends by material_name for multi-line chart
  const materialNames = [...new Set(priceTrends.map((t) => t.material_name))]
  const trendsByDate = priceTrends.reduce<Record<string, Record<string, unknown>>>((acc, item) => {
    if (!acc[item.date]) acc[item.date] = { date: item.date }
    acc[item.date][item.material_name] = item.price_per_ton
    return acc
  }, {})
  const trendData = Object.values(trendsByDate)

  // Colors for multiple material lines
  const lineColors = ['#2563EB', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899']

  const supplierColumns: Column<AnalitikSupplierComparison>[] = [
    {
      key: 'name',
      label: 'Поставщик',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {String(item.name)}
        </span>
      ),
    },
    {
      key: 'purchases',
      label: 'Закупок',
      align: 'right',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {Number(item.purchases)}
        </span>
      ),
    },
    {
      key: 'avg_price',
      label: 'Средняя цена (₽/т)',
      align: 'right',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {Number(item.avg_price).toLocaleString()}
        </span>
      ),
    },
  ]

  const totalCost = materialSummary.reduce((sum, m) => sum + Number(m.total), 0)
  const totalItems = materialSummary.reduce((sum, m) => sum + Number(m.count), 0)

  return (
    <div className="p-4 sm:p-8">
      <PageHeader
        title="Аналитический дашборд"
        description="Тренды цен, сравнение поставщиков, анализ по материалам"
      />

      {/* Material summary cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {materialSummary.map((m) => (
          <Card key={m.material_category} className="p-5">
            <div className="flex items-start justify-between mb-3">
              <div className="w-2 h-2 rounded-full bg-blue-500" />
              <Package className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
            </div>
            <p className="text-2xl font-bold tracking-tight text-neutral-900 dark:text-neutral-50">
              {isLoading ? '—' : Number(m.count)}
            </p>
            <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
              {m.material_category}
            </p>
            <p className="mt-2 text-sm text-neutral-600 dark:text-neutral-400">
              {isLoading ? '—' : `${Number(m.total).toLocaleString()} ₽`}
            </p>
          </Card>
        ))}

        {/* Total summary */}
        {materialSummary.length > 0 && (
          <Card className="p-5 border-blue-200 dark:border-blue-900/40 bg-blue-50/50 dark:bg-blue-950/20">
            <div className="flex items-start justify-between mb-3">
              <div className="w-2 h-2 rounded-full bg-blue-600" />
              <BarChart3 className="h-4 w-4 text-blue-500" strokeWidth={1.5} />
            </div>
            <p className="text-2xl font-bold tracking-tight text-blue-700 dark:text-blue-300">
              {isLoading ? '—' : totalItems}
            </p>
            <p className="mt-1 text-xs font-medium uppercase tracking-wide text-blue-600 dark:text-blue-400">
              Всего закупок
            </p>
            <p className="mt-2 text-sm text-blue-600 dark:text-blue-400">
              {isLoading ? '—' : `${totalCost.toLocaleString()} ₽`}
            </p>
          </Card>
        )}
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Price Trends */}
        <ChartCard title="Тренды цен по материалам" subtitle="Динамика цен за 12 месяцев" loading={isLoading}>
          {trendData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
                <XAxis dataKey="date" tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <Tooltip contentStyle={tooltipStyle(dark)} />
                <Legend />
                {materialNames.map((name, i) => (
                  <Line
                    key={name}
                    type="monotone"
                    dataKey={name}
                    name={name}
                    stroke={lineColors[i % lineColors.length]}
                    strokeWidth={2}
                    dot={false}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-neutral-500 dark:text-neutral-400 text-center py-12">
              Нет данных о трендах цен
            </p>
          )}
        </ChartCard>

        {/* Supplier Avg Price Bar */}
        <ChartCard title="Средняя цена по поставщикам" subtitle="₽/тонна" loading={isLoading}>
          {supplierComparison.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={supplierComparison}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <Tooltip contentStyle={tooltipStyle(dark)} />
                <Line
                  type="monotone"
                  dataKey="avg_price"
                  name="Средняя цена"
                  stroke="#2563EB"
                  strokeWidth={2}
                  dot={{ fill: '#2563EB', strokeWidth: 0, r: 3 }}
                  activeDot={{ r: 5, strokeWidth: 0 }}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-neutral-500 dark:text-neutral-400 text-center py-12">
              Нет данных о поставщиках
            </p>
          )}
        </ChartCard>
      </div>

      {/* Supplier Comparison Table */}
      <section className="mb-8">
        <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-50 mb-4">
          Сравнение поставщиков
        </h2>
        <Card className="overflow-hidden">
          <DataTable
            columns={supplierColumns}
            data={supplierComparison}
            emptyMessage="Нет данных о поставщиках"
            emptyIcon={<TrendingUp className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
          />
        </Card>
      </section>
    </div>
  )
}
