import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, PageHeader, Input } from '../components/ui'
import ErrorState from '../components/shared/ErrorState'

interface ReportType {
  type: string
  name: string
  description: string
}

interface ReportData {
  type: string
  title: string
  generated_at: string
  period: { from: string | null; to: string | null }
  summary?: Record<string, unknown>
  metrics?: Record<string, unknown>
  items?: Record<string, unknown>[]
}

function ReportCard({ report, onSelect, selected }: { report: ReportType; onSelect: () => void; selected: boolean }) {
  return (
    <button
      onClick={onSelect}
      className={`p-4 rounded-xl border text-left transition-all ${
        selected
          ? 'border-blue-500 bg-blue-50/50 dark:bg-blue-900/20 shadow-sm'
          : 'border-neutral-200 dark:border-neutral-700 hover:border-neutral-300 dark:hover:border-neutral-600'
      }`}
    >
      <h3 className="font-medium text-slate-800 dark:text-slate-100">{report.name}</h3>
      <p className="text-xs text-neutral-500 dark:text-neutral-400 mt-1">{report.description}</p>
    </button>
  )
}

function ReportTable({ items }: { items: Record<string, unknown>[] }) {
  if (!items || items.length === 0) return null

  const columns = Object.keys(items[0]).slice(0, 6)

  return (
    <div className="mt-4 overflow-x-auto">
      <table className="min-w-full text-sm">
        <thead>
          <tr className="border-b border-neutral-200 dark:border-neutral-700">
            {columns.map(col => (
              <th key={col} className="text-left py-2 px-3 text-xs font-medium text-neutral-500 dark:text-neutral-400">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.slice(0, 20).map((item, i) => (
            <tr key={i} className="border-b border-neutral-100 dark:border-neutral-800/50 hover:bg-neutral-50 dark:hover:bg-neutral-800/30 transition-colors">
              {columns.map(col => (
                <td key={col} className="py-2 px-3 text-neutral-700 dark:text-neutral-300">
                  {typeof item[col] === 'number' ? (item[col] as number).toLocaleString('ru-RU') : String(item[col] ?? '')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {items.length > 20 && (
        <p className="text-xs text-neutral-400 mt-2 px-3">...ещё {items.length - 20} строк</p>
      )}
    </div>
  )
}

export default function Reports() {
  const [selectedType, setSelectedType] = useState<string | null>(null)
  const [dateFrom, setDateFrom] = useState('')
  const [dateTo, setDateTo] = useState('')

  const { data: reportTypes, isError: typesError, refetch: refetchTypes } = useQuery<{ reports: ReportType[] }>({
    queryKey: ['reportTypes'],
    queryFn: () => fetch('/api/reports/available/list').then(r => r.json()),
  })

  const { data: reportData, isLoading } = useQuery<ReportData>({
    queryKey: ['report', selectedType, dateFrom, dateTo],
    queryFn: () => {
      const params = new URLSearchParams()
      if (dateFrom) params.set('date_from', dateFrom)
      if (dateTo) params.set('date_to', dateTo)
      return fetch(`/api/reports/${selectedType}?${params}`).then(r => r.json())
    },
    enabled: !!selectedType,
  })

  if (typesError) {
    return (
      <div className="p-6 sm:p-8">
        <PageHeader title="Отчёты" description="Генерация отчётов по закупкам, качеству и KPI" />
        <ErrorState
          message="Не удалось загрузить список отчётов"
          onRetry={refetchTypes}
        />
      </div>
    )
  }

  return (
    <div className="p-6 sm:p-8 space-y-6">
      <PageHeader
        title="Отчёты"
        description="Генерация отчётов по закупкам, качеству и KPI"
      />

      {/* Report type selection */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {reportTypes?.reports.map(report => (
          <ReportCard
            key={report.type}
            report={report}
            onSelect={() => setSelectedType(report.type)}
            selected={selectedType === report.type}
          />
        ))}
      </div>

      {/* Date filters */}
      {selectedType && (
        <Card className="p-4">
          <div className="flex flex-wrap gap-4 items-end">
            <div>
              <label className="block text-xs font-medium text-neutral-500 dark:text-neutral-400 mb-1.5">С</label>
              <Input
                type="date"
                value={dateFrom}
                onChange={e => setDateFrom(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-neutral-500 dark:text-neutral-400 mb-1.5">По</label>
              <Input
                type="date"
                value={dateTo}
                onChange={e => setDateTo(e.target.value)}
              />
            </div>
          </div>
        </Card>
      )}

      {/* Report content */}
      {isLoading && (
        <div className="flex items-center justify-center h-32">
          <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
        </div>
      )}

      {reportData && !isLoading && (
        <Card className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-slate-800 dark:text-slate-100">{reportData.title}</h2>
            <span className="text-xs text-neutral-400">
              {new Date(reportData.generated_at).toLocaleString('ru-RU')}
            </span>
          </div>

          {/* Metrics summary */}
          {(reportData.metrics || reportData.summary) && (
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
              {Object.entries(reportData.metrics || reportData.summary || {}).slice(0, 4).map(([key, value]) => (
                <div key={key} className="p-3 bg-neutral-50 dark:bg-neutral-800/50 rounded-lg">
                  <div className="text-[10px] font-medium uppercase tracking-wide text-neutral-400 mb-1">{key}</div>
                  <div className="text-lg font-semibold text-slate-800 dark:text-slate-100">
                    {typeof value === 'number' ? value.toLocaleString('ru-RU') : String(value)}
                  </div>
                </div>
              ))}
            </div>
          )}

          {reportData.items && <ReportTable items={reportData.items} />}
        </Card>
      )}
    </div>
  )
}
