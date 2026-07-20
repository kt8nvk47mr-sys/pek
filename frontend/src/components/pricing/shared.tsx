export const typeLabels: Record<string, string> = {
  fixed: 'Фикс.',
  floating: 'Плавающая',
  hybrid: 'Гибрид',
}

export function BreakdownRow({ label, value, currency, accent, isPercent }: {
  label: string; value: number; currency: string; accent?: boolean; isPercent?: boolean
}) {
  if (!accent && value === 0) return null
  return (
    <div className="flex justify-between items-center py-1.5 border-b border-slate-50 last:border-0">
      <span className="text-xs text-slate-500">{label}</span>
      <span className={`text-xs font-medium ${
        value > 0 ? 'text-red-500' : value < 0 ? 'text-emerald-600' : 'text-slate-400'
      }`}>
        {isPercent ? `${value}%` : `${value > 0 ? '+' : ''}${value.toLocaleString()} ${currency}`}
      </span>
    </div>
  )
}

export function StatCard({ label, value, accent }: { label: string; value: string; accent: string }) {
  const colors: Record<string, string> = {
    emerald: 'border-emerald-200 bg-emerald-50 dark:border-emerald-800 dark:bg-emerald-950',
    red: 'border-red-200 bg-red-50 dark:border-red-800 dark:bg-red-950',
    amber: 'border-amber-200 bg-amber-50 dark:border-amber-800 dark:bg-amber-950',
    blue: 'border-blue-200 bg-blue-50 dark:border-blue-800 dark:bg-blue-950',
  }
  return (
    <div className={`rounded-2xl border p-4 ${colors[accent] || colors.amber}`}>
      <p className="text-xs font-medium text-slate-500 dark:text-slate-400">{label}</p>
      <p className="text-lg font-bold text-slate-800 dark:text-slate-100 mt-1">{value}</p>
    </div>
  )
}

export function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div>
      <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2">{title}</h4>
      {children}
    </div>
  )
}

export function Loader() {
  return (
    <div className="flex items-center justify-center py-20">
      <div className="w-8 h-8 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin" />
    </div>
  )
}
