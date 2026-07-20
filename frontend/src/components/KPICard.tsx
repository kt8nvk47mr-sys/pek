import { LucideIcon } from 'lucide-react'
import { Link } from 'react-router-dom'

interface KPICardProps {
  title: string
  value: string | number
  icon: LucideIcon
  color?: 'blue' | 'emerald' | 'amber' | 'red'
  danger?: boolean
  loading?: boolean
  href?: string
}

const dotColors: Record<string, string> = {
  blue: 'bg-blue-500',
  emerald: 'bg-emerald-500',
  amber: 'bg-amber-500',
  red: 'bg-red-500',
}

const renderIcon = (Icon: LucideIcon) => (
  <Icon className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
)

export default function KPICard({ title, value, icon, color = 'blue', danger, loading, href }: KPICardProps) {
  const isLoading = loading
  const card = (
    <div className={`rounded-xl border bg-white p-5 shadow-luxury transition-colors duration-200
      dark:bg-neutral-900
      ${danger
        ? 'border-red-200 dark:border-red-900/50'
        : 'border-neutral-100 dark:border-neutral-800'
      }`}
    >
      <div className="flex items-start justify-between mb-3">
        <div className={`w-2 h-2 rounded-full ${dotColors[color] ?? dotColors.blue}`} />
        {renderIcon(icon)}
      </div>

      {isLoading ? (
        <div className="h-8 w-24 animate-pulse rounded bg-neutral-100 dark:bg-neutral-800" />
      ) : (
        <p
          className={`text-2xl font-bold tracking-tight animate-[fadeIn_0.4s_ease-out]
            ${danger
              ? 'text-red-600 dark:text-red-400'
              : 'text-neutral-900 dark:text-neutral-50'
            }`}
        >
          {value}
        </p>
      )}

      <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
        {title}
      </p>
    </div>
  )

  if (href) {
    return (
      <Link to={href} className="block hover:shadow-md transition-shadow duration-200">
        {card}
      </Link>
    )
  }

  return card
}
