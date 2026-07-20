import { Card } from '../ui'

interface ChartCardProps {
  title: string
  subtitle?: string
  children: React.ReactNode
  loading?: boolean
}

function ChartSkeleton() {
  return (
    <div className="h-[280px] flex flex-col gap-3 p-2">
      {/* Y-axis labels */}
      <div className="flex-1 flex items-end gap-2">
        <div className="w-8 flex flex-col gap-2 justify-between h-full">
          <div className="skeleton h-3 w-8 rounded" />
          <div className="skeleton h-3 w-6 rounded" />
          <div className="skeleton h-3 w-8 rounded" />
          <div className="skeleton h-3 w-5 rounded" />
        </div>
        {/* Chart area */}
        <div className="flex-1 flex items-end">
          <div className="skeleton w-full h-full rounded-lg" />
        </div>
      </div>
      {/* X-axis labels */}
      <div className="flex gap-4 justify-between px-10">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="skeleton h-3 w-12 rounded" />
        ))}
      </div>
    </div>
  )
}

export default function ChartCard({ title, subtitle, children, loading }: ChartCardProps) {
  return (
    <Card className="p-5">
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-neutral-900 dark:text-neutral-50">{title}</h3>
        {subtitle && <p className="text-xs text-neutral-400">{subtitle}</p>}
      </div>
      {loading ? <ChartSkeleton /> : children}
    </Card>
  )
}
