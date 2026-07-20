import {
  LineChart, Line, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import { useTheme } from '../context/ThemeContext'
import { tooltipStyle, gridColor, tickColor } from '../lib/chartTheme'

const TIME_RE = /^(month|date|period|year|quarter|day)$/i
const COLORS = ['#3b82f6', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6', '#06b6d4']

export default function AutoChart({ data }: { data: Record<string, unknown>[] }) {
  const { theme } = useTheme()
  const dark = theme === 'dark'

  if (data.length < 2) return null
  const keys = Object.keys(data[0])

  const timeKey = keys.find((k) => TIME_RE.test(k))
  if (!timeKey) return null

  const valueKeys = keys.filter((k) => {
    if (k === timeKey) return false
    const v = data[0][k]
    return typeof v === 'number' || (typeof v === 'string' && v !== '' && !isNaN(Number(v)))
  })
  if (valueKeys.length === 0) return null

  const chartData = data.map((row) => {
    const r: Record<string, string | number> = { [timeKey]: String(row[timeKey] ?? '') }
    for (const vk of valueKeys) {
      const v = row[vk]
      r[vk] = typeof v === 'number' ? v : Number(v) || 0
    }
    return r
  })

  const Chart = chartData.length <= 8 ? BarChart : LineChart

  return (
    <div className="mb-3 bg-neutral-50 dark:bg-neutral-900 rounded-xl p-3 border border-neutral-100 dark:border-neutral-700">
      <p className="text-[10px] text-neutral-400 mb-2 uppercase tracking-wide font-medium">График</p>
      <ResponsiveContainer width="100%" height={Math.min(250, 120 + chartData.length * 12)}>
        <Chart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} />
          <XAxis dataKey={timeKey} tick={{ fontSize: 10, fill: tickColor(dark) }} />
          <YAxis tick={{ fontSize: 10, fill: tickColor(dark) }} />
          <Tooltip contentStyle={{ ...tooltipStyle(dark), fontSize: '12px' }} />
          {valueKeys.length > 1 && <Legend />}
          {valueKeys.map((vk, i) =>
            chartData.length <= 8
              ? <Bar key={vk} dataKey={vk} fill={COLORS[i % COLORS.length]} radius={[4, 4, 0, 0]} />
              : <Line key={vk} type="monotone" dataKey={vk} stroke={COLORS[i % COLORS.length]} strokeWidth={2} dot={{ r: 3 }} />
          )}
        </Chart>
      </ResponsiveContainer>
    </div>
  )
}
