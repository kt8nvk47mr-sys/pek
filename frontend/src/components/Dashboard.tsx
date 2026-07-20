import { useState, useMemo } from 'react'
import {
  LineChart, Line, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import { TrendingUp, Package, DollarSign, AlertTriangle } from 'lucide-react'
import { useTheme } from '../context/ThemeContext'
import { tooltipStyle, tickColor, gridColor } from '../lib/chartTheme'
import KPICard from './KPICard'
import ChartCard from './shared/ChartCard'
import ErrorState from './shared/ErrorState'
import { useKpi, usePriceTrend, useSupplierComparison, useMarketComparison, useForecast, useSeasonalHeatmap } from '../hooks'

const PERIOD_OPTIONS = [
  { value: 3, label: '3 мес.' },
  { value: 6, label: '6 мес.' },
  { value: 12, label: '12 мес.' },
]

export default function Dashboard() {
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const [period, setPeriod] = useState(12)

  const { data: kpi, isError: kpiError } = useKpi()
  const { data: trend = [], isLoading: trendLoading, isError: trendError } = usePriceTrend(period)
  const { data: suppliers = [], isLoading: suppliersLoading, isError: suppliersError } = useSupplierComparison()
  const { data: market = [], isLoading: marketLoading, isError: marketError } = useMarketComparison()
  const { data: forecast, isLoading: forecastLoading, isError: forecastError } = useForecast('pitch', 6)
  const { data: heatmapData = [] } = useSeasonalHeatmap()

  // Build heatmap grid: rows = plants, cols = months
  const heatmap = useMemo(() => {
    if (!heatmapData.length) return { months: [] as string[], plants: [] as string[], grid: {} as Record<string, number>, maxVol: 0 }
    const months = [...new Set(heatmapData.map((d) => d.month))].sort()
    const plants = [...new Set(heatmapData.map((d) => d.plant))]
    const grid: Record<string, number> = {}
    let maxVol = 0
    for (const d of heatmapData) {
      const key = d.month + '|' + d.plant
      grid[key] = d.volume_tons
      if (d.volume_tons > maxVol) maxVol = d.volume_tons
    }
    return { months, plants, grid, maxVol }
  }, [heatmapData])

  if (kpiError || trendError || suppliersError || marketError || forecastError) {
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
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8 stagger-children">
        <div>
          <KPICard
            title="Всего закупок"
            value={kpi?.total_purchases ?? '—'}
            icon={Package}
            color="blue"
            loading={!kpi}
          />
        </div>
        <div>
          <KPICard
            title="Объём закупок"
            value={kpi ? `${kpi.total_volume.toLocaleString()} т` : '—'}
            icon={TrendingUp}
            color="emerald"
            loading={!kpi}
          />
        </div>
        <div>
          <KPICard
            title="Средняя цена"
            value={kpi ? `${kpi.avg_price.toLocaleString()} ₽/т` : '—'}
            icon={DollarSign}
            color="amber"
            loading={!kpi}
          />
        </div>
        <div>
          <KPICard
            title="Брак по ТУ"
            value={kpi ? `${kpi.fail_rate.toFixed(1)}%` : '—'}
            icon={AlertTriangle}
            color={kpi && kpi.fail_rate > 5 ? 'red' : 'emerald'}
            danger={!!kpi && kpi.fail_rate > 5}
            loading={!kpi}
          />
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 stagger-children">
        {/* Price Trend */}
        <div>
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
        </div>

        {/* Market Comparison */}
        <div>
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

        {/* Supplier Volume */}
        <div>
          <ChartCard title="Объём по поставщикам" subtitle="Тонн за весь период" loading={suppliersLoading}>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={suppliers} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
                <XAxis type="number" tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <YAxis dataKey="supplier_name" type="category" width={120} tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <Tooltip contentStyle={tooltipStyle(dark)} />
                <Bar dataKey="total_volume" fill="#171717" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* Quality Pass Rate */}
        <div>
          <ChartCard title="Качество по поставщикам" subtitle="% соответствия ТУ" loading={suppliersLoading}>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={suppliers}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
                <XAxis dataKey="supplier_name" tick={{ fontSize: 10, fill: tickColor(dark) }} />
                <YAxis domain={[80, 100]} tick={{ fontSize: 11, fill: tickColor(dark) }} />
                <Tooltip contentStyle={tooltipStyle(dark)} />
                <Bar dataKey="pass_rate_pct" fill="#171717" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>
      </div>

      {/* Forecast */}
      {forecast && forecast.forecast.length > 0 && (
        <div
          className="mt-6 animate-[fadeIn_0.4s_ease-out_0.5s_both]"
        >
          <ChartCard
            title={`Прогноз: ${forecast.series_name}`}
            subtitle={`${forecast.method} — прогноз на ${forecast.forecast.length} мес.`}
            loading={forecastLoading}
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
                  stroke="#2563EB"
                  strokeWidth={2}
                  dot={{ r: 2 }}
                  connectNulls={false}
                />
                <Line
                  data={forecast.forecast}
                  type="monotone"
                  dataKey="value"
                  name="Прогноз"
                  stroke="#171717"
                  strokeWidth={2}
                  strokeDasharray="6 3"
                  dot={{ r: 3, fill: '#171717' }}
                />
                <Line
                  data={forecast.forecast}
                  type="monotone"
                  dataKey="upper"
                  name="Верх CI"
                  stroke="#17171733"
                  strokeWidth={1}
                  strokeDasharray="3 3"
                  dot={false}
                />
                <Line
                  data={forecast.forecast}
                  type="monotone"
                  dataKey="lower"
                  name="Низ CI"
                  stroke="#17171733"
                  strokeWidth={1}
                  strokeDasharray="3 3"
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>
      )}

      {/* V1: Seasonal Heatmap */}
      {heatmap.plants.length > 0 && (
        <div className="mt-6 animate-[fadeIn_0.4s_ease-out_0.6s_both]">
          <ChartCard
            title="Сезонные закупки"
            subtitle="Объём (т) по площадкам и месяцам за год"
          >
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <caption className="sr-only">Сезонные закупки по площадкам</caption>
                <thead>
                  <tr>
                    <th className="px-2 py-1 text-left font-medium text-neutral-500">Площадка</th>
                    {heatmap.months.map((m) => (
                      <th key={m} className="px-1 py-1 text-center font-medium text-neutral-500 min-w-[60px]">
                        {m.slice(5)}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {heatmap.plants.map((plant) => (
                    <tr key={plant}>
                      <td className="px-2 py-1 font-medium text-slate-700 dark:text-slate-300 whitespace-nowrap">{plant}</td>
                      {heatmap.months.map((m) => {
                        const vol = heatmap.grid[m + '|' + plant] ?? 0
                        const intensity = heatmap.maxVol ? vol / heatmap.maxVol : 0
                        return (
                          <td
                            key={m}
                            className="px-1 py-1 text-center rounded"
                            style={{
                              backgroundColor: intensity > 0
                                ? `rgba(37, 99, 235, ${0.1 + intensity * 0.7})`
                                : dark ? 'rgba(255,255,255,0.03)' : 'rgba(0,0,0,0.02)',
                              color: intensity > 0.5 ? '#fff' : undefined,
                            }}
                            title={plant + ' ' + m + ': ' + vol.toLocaleString() + ' т'}
                          >
                            {vol > 0 ? vol.toLocaleString() : '—'}
                          </td>
                        )
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </ChartCard>
        </div>
      )}
    </div>
  )
}
