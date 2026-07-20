import { LineChart, Line, ResponsiveContainer } from 'recharts'

interface SparklineProps {
  data: { date: string; volume_tons: number }[]
  color?: string
  height?: number
  width?: number
}

export default function Sparkline({ data, color = '#2563EB', height = 24, width = 80 }: SparklineProps) {
  if (!data.length) return <span className="text-neutral-400">—</span>
  return (
    <ResponsiveContainer width={width} height={height}>
      <LineChart data={data}>
        <Line
          type="monotone"
          dataKey="volume_tons"
          stroke={color}
          strokeWidth={1.5}
          dot={false}
          isAnimationActive={false}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}
