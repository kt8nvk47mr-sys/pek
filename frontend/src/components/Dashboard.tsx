import { useEffect, useState } from 'react'
import {
  LineChart, Line, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import { getKPI, getPriceTrend, getSupplierComparison, getMarketComparison, getForecast } from '../api/client'
import { useTheme } from '../context/ThemeContext'
import { tooltipStyle, tickColor, gridColor } from '../utils/theme'
import KPICard from './KPICard'
import type { KPIMetrics, PriceTrend, SupplierComparison, MarketComparison, ForecastResult } from '../types'

export default function Dashboard() {
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const [kpi, setKpi] = useState<KPIMetrics | null>(null)
  const [trend, setTrend] = useState<PriceTrend[]>([])
  const [suppliers, setSuppliers] = useState<SupplierComparison[]>([])
  const [market, setMarket] = useState<MarketComparison[]>([])
  const [forecast, setForecast] = useState<ForecastResult | null>(null)

  useEffect(() => {
    getKPI().then(setKpi)
    getPriceTrend(12).then(setTrend)
    getSupplierComparison().then(setSuppliers)
    getMarketComparison().then(setMarket)
    getForecast('pitch', 6).then(setForecast)
  }, [])

  return (
    <div className="p-4 sm:p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-800 dark:text-slate-100">Дашборд</h1>
        <p className="text-slate-500 dark:text-slate-400 mt-1">Аналитика закупок КУП и нефтяного кокса</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-5 mb-8">
        <KPICard
          title="Всего закупок"
          value={kpi?.total_purchases ?? '—'}
          icon="📋"
          color="blue"
        />
        <KPICard
          title="Объём закупок"
          value={kpi ? `${kpi.total_volume.toLocaleString()} т` : '—'}
          icon="📦"
          color="emerald"
        />
        <KPICard
          title="Средняя цена"
          value={kpi ? `${kpi.avg_price.toLocaleString()} ₽/т` : '—'}
          icon="💰"
          color="amber"
        />
        <KPICard
          title="Брак по ТУ"
          value={kpi ? `${kpi.fail_rate.toFixed(1)}%` : '—'}
          icon="⚠️"
          color={kpi && kpi.fail_rate > 5 ? 'red' : 'emerald'}
          danger={!!kpi && kpi.fail_rate > 5}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Price Trend */}
        <ChartCard title="Тренд цен на пек" subtitle="₽/тонна за 12 месяцев">
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis dataKey="month" tick={{ fontSize: 12, fill: tickColor(dark) }} />
              <YAxis tick={{ fontSize: 12, fill: tickColor(dark) }} />
              <Tooltip contentStyle={tooltipStyle(dark)} />
              <Line
                type="monotone"
                dataKey="avg_price"
                stroke="#3b82f6"
                strokeWidth={3}
                dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Market Comparison */}
        <ChartCard title="Цены: мы vs рынок" subtitle="Сравнение с рыночными котировками">
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={market}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis dataKey="month" tick={{ fontSize: 12, fill: tickColor(dark) }} />
              <YAxis tick={{ fontSize: 12, fill: tickColor(dark) }} />
              <Tooltip contentStyle={tooltipStyle(dark)} />
              <Legend />
              <Line type="monotone" dataKey="our_price" name="Наши закупки" stroke="#3b82f6" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="market_price" name="Рынок" stroke="#94a3b8" strokeWidth={2} dot={false} strokeDasharray="5 5" />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Supplier Volume */}
        <ChartCard title="Объём по поставщикам" subtitle="Тонн за весь период">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={suppliers} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis type="number" tick={{ fontSize: 12, fill: tickColor(dark) }} />
              <YAxis dataKey="supplier_name" type="category" width={120} tick={{ fontSize: 11, fill: tickColor(dark) }} />
              <Tooltip contentStyle={tooltipStyle(dark)} />
              <Bar dataKey="total_volume" fill="#3b82f6" radius={[0, 8, 8, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Quality Pass Rate */}
        <ChartCard title="Качество по поставщикам" subtitle="% соответствия ТУ">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={suppliers}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
              <XAxis dataKey="supplier_name" tick={{ fontSize: 10, fill: tickColor(dark) }} />
              <YAxis domain={[80, 100]} tick={{ fontSize: 12, fill: tickColor(dark) }} />
              <Tooltip contentStyle={tooltipStyle(dark)} />
              <Bar dataKey="pass_rate_pct" fill="#10b981" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      {/* Forecast */}
      {forecast && forecast.forecast.length > 0 && (
        <div className="mt-6">
          <ChartCard
            title={`Прогноз: ${forecast.series_name}`}
            subtitle={`${forecast.method} — прогноз на ${forecast.forecast.length} мес.`}
          >
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={[...forecast.historical, ...forecast.forecast]}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
                <XAxis
                  dataKey="month"
                  tick={{ fontSize: 11, fill: tickColor(dark) }}
                  interval={Math.max(0, Math.floor((forecast.historical.length + forecast.forecast.length) / 8))}
                />
                <YAxis tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <Tooltip contentStyle={tooltipStyle(dark)} />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="value"
                  name="Факт"
                  stroke="#3b82f6"
                  strokeWidth={2}
                  dot={{ r: 3 }}
                  connectNulls={false}
                />
                {/* Forecast points */}
                <Line
                  data={forecast.forecast}
                  type="monotone"
                  dataKey="value"
                  name="Прогноз"
                  stroke="#f59e0b"
                  strokeWidth={2}
                  strokeDasharray="6 3"
                  dot={{ r: 4, fill: '#f59e0b' }}
                />
                {/* Confidence band — upper */}
                <Line
                  data={forecast.forecast}
                  type="monotone"
                  dataKey="upper"
                  name="Верх CI"
                  stroke="#f59e0b33"
                  strokeWidth={1}
                  strokeDasharray="3 3"
                  dot={false}
                />
                {/* Confidence band — lower */}
                <Line
                  data={forecast.forecast}
                  type="monotone"
                  dataKey="lower"
                  name="Низ CI"
                  stroke="#f59e0b33"
                  strokeWidth={1}
                  strokeDasharray="3 3"
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>
      )}
    </div>
  )
}

function ChartCard({ title, subtitle, children }: { title: string; subtitle: string; children: React.ReactNode }) {
  return (
    <div className="bg-white dark:bg-slate-800 rounded-2xl p-5 shadow-sm border border-slate-100 dark:border-slate-700">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100">{title}</h3>
        <p className="text-sm text-slate-500 dark:text-slate-400">{subtitle}</p>
      </div>
      {children}
    </div>
  )
}
