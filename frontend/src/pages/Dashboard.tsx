import { useState, useCallback } from 'react'
import {
  LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import { TrendingUp, Package, DollarSign, AlertTriangle } from 'lucide-react'
import { useTheme } from '../context/ThemeContext'
import { useRole } from '../context/RoleContext'
import { tooltipStyle, tickColor, gridColor } from '../lib/chartTheme'
import KPICard from '../components/KPICard'
import ChartCard from '../components/shared/ChartCard'
import ErrorState from '../components/shared/ErrorState'
import DashboardZakupshchik from './DashboardZakupshchik'
import DashboardAnalitik from './DashboardAnalitik'
import DashboardRukovoditel from './DashboardRukovoditel'
import DashboardDirector from './DashboardDirector'
import { useKpi, usePriceTrend, useMarketComparison, useWebSocket } from '../hooks'

const PERIOD_OPTIONS = [
  { value: 3, label: '3 мес.' },
  { value: 6, label: '6 мес.' },
  { value: 12, label: '12 мес.' },
]

export default function Dashboard() {
  const { role } = useRole()
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const [period, setPeriod] = useState(12)

  const { data: kpi, isError: kpiError, refetch: refetchKpi } = useKpi()
  const { data: trend = [], isLoading: trendLoading, isError: trendError } = usePriceTrend(period)
  const { data: market = [], isLoading: marketLoading, isError: marketError } = useMarketComparison()

  const handleKpiMessage = useCallback(() => { refetchKpi() }, [refetchKpi])

  // Live KPI updates via WebSocket
  useWebSocket({
    channel: 'kpi',
    onMessage: handleKpiMessage,
  })

  if (role === 'zakupshchik') {
    return <DashboardZakupshchik />
  }

  if (role === 'analitik') {
    return <DashboardAnalitik />
  }

  if (role === 'rukovoditel') {
    return <DashboardRukovoditel />
  }

  if (role === 'director') {
    return <DashboardDirector />
  }

  if (kpiError || trendError || marketError) {
    return (
      <div className="p-4 sm:p-8">
        <ErrorState message="Не удалось загрузить данные дашборда" />
      </div>
    )
  }

  return (
    <div className="p-4 sm:p-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-8">
        <div>
          <h1 className="text-2xl font-semibold text-neutral-900 dark:text-neutral-50">
            Дашборд
          </h1>
          <p className="mt-1 text-sm text-neutral-500">
            Аналитика закупок КУП и нефтяного кокса
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs text-neutral-500">Период:</span>
          <div className="flex rounded-lg border border-neutral-200 dark:border-neutral-700 overflow-hidden">
            {PERIOD_OPTIONS.map((opt) => (
              <button
                key={opt.value}
                onClick={() => setPeriod(opt.value)}
                aria-pressed={period === opt.value}
                className={`px-3 py-1.5 text-xs font-medium transition-colors ${
                  period === opt.value
                    ? 'bg-slate-800 dark:bg-slate-200 text-white dark:text-slate-800'
                    : 'bg-white dark:bg-neutral-900 text-neutral-600 dark:text-neutral-400 hover:bg-neutral-50 dark:hover:bg-neutral-800'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <KPICard
          title="Всего закупок"
          value={kpi?.total_purchases ?? '—'}
          icon={Package}
          color="blue"
          loading={!kpi}
        />
        <KPICard
          title="Объём закупок"
          value={kpi ? `${kpi.total_volume.toLocaleString()} т` : '—'}
          icon={TrendingUp}
          color="emerald"
          loading={!kpi}
        />
        <KPICard
          title="Средняя цена"
          value={kpi ? `${kpi.avg_price.toLocaleString()} ₽/т` : '—'}
          icon={DollarSign}
          color="amber"
          loading={!kpi}
        />
        <KPICard
          title="Брак по ТУ"
          value={kpi ? `${kpi.fail_rate.toFixed(1)}%` : '—'}
          icon={AlertTriangle}
          color={kpi && kpi.fail_rate > 5 ? 'red' : 'emerald'}
          danger={!!kpi && kpi.fail_rate > 5}
          loading={!kpi}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Price Trend */}
        <ChartCard title="Тренд цен на пек" subtitle={`₽/тонна за ${period} мес.`} loading={trendLoading}>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis dataKey="month" tick={{ fontSize: 11, fill: tickColor(dark) }} />
              <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
              <Tooltip contentStyle={tooltipStyle(dark)} />
              <Line
                type="monotone"
                dataKey="avg_price"
                stroke="#2563EB"
                strokeWidth={2}
                dot={{ fill: '#2563EB', strokeWidth: 0, r: 3 }}
                activeDot={{ r: 5, strokeWidth: 0 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Market Comparison */}
        <ChartCard title="Цены: мы vs рынок" subtitle="Сравнение с рыночными котировками" loading={marketLoading}>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={market}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis dataKey="month" tick={{ fontSize: 11, fill: tickColor(dark) }} />
              <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
              <Tooltip contentStyle={tooltipStyle(dark)} />
              <Legend />
              <Line type="monotone" dataKey="our_price" name="Наши закупки" stroke="#2563EB" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="market_price" name="Рынок" stroke="#A3A3A3" strokeWidth={1.5} dot={false} strokeDasharray="5 5" />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </div>
  )
}
