import {
  BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine, Cell
} from 'recharts'
import { useTheme } from '../../context/ThemeContext'
import { tooltipStyle, gridColor, tickColor } from '../../lib/chartTheme'
import type { SensitivityItem } from '../../api/types'

export default function SensitivityTornado({ results }: { results: SensitivityItem[] }) {
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const sorted = [...results].sort((a, b) => Math.abs(b.price_change) - Math.abs(a.price_change))

  return (
    <ResponsiveContainer width="100%" height={Math.max(200, sorted.length * 48)}>
      <BarChart data={sorted} layout="vertical" margin={{ left: 130, right: 30 }}>
        <CartesianGrid strokeDasharray="3 3" stroke={gridColor(dark)} horizontal={false} />
        <XAxis
          type="number"
          tick={{ fontSize: 11, fill: tickColor(dark) }}
          tickFormatter={(v) => `${v > 0 ? '+' : ''}${v.toFixed(0)}`}
        />
        <YAxis
          type="category"
          dataKey="parameter"
          tick={{ fontSize: 12, fill: tickColor(dark) }}
          width={130}
        />
        <Tooltip
          contentStyle={tooltipStyle(dark)}
          formatter={(value: number, _name: string, props) => {
            const p = props.payload as SensitivityItem | undefined
            if (!p) return [value, _name]
            return [
              `${p.price_before.toFixed(0)} → ${p.price_after.toFixed(0)} (${value > 0 ? '+' : ''}${value.toFixed(0)} ₽)`,
              `${p.parameter} (±${p.delta_pct}%)`,
            ]
          }}
        />
        <ReferenceLine x={0} stroke="#94a3b8" strokeWidth={1.5} />
        <Bar dataKey="price_change" radius={[0, 6, 6, 0]} barSize={28}>
          {sorted.map((entry, i) => (
            <Cell key={i} fill={entry.price_change > 0 ? '#ef4444' : '#10b981'} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
