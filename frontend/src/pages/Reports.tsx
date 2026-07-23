import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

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
      className={`p-4 rounded-lg border text-left transition-all ${
        selected
          ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
          : 'border-neutral-200 dark:border-neutral-700 hover:border-neutral-300 dark:hover:border-neutral-600'
      }`}
    >
      <h3 className="font-medium text-neutral-900 dark:text-white">{report.name}</h3>
      <p className="text-sm text-neutral-500 dark:text-neutral-400 mt-1">{report.description}</p>
    </button>
  )
}

function ReportSummary({ data }: { data: ReportData }) {
  if (!data.summary && !data.metrics) return null

  const metrics = data.metrics || data.summary || {}
  return (
    <div className="mt-4 p-4 bg-neutral-50 dark:bg-neutral-800 rounded-lg">
      <h4 className="text-sm font-medium text-neutral-700 dark:text-neutral-300 mb-2">Сводка</h4>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {Object.entries(metrics).map(([key, value]) => (
          <div key={key}>
            <div className="text-xs text-neutral-500 dark:text-neutral-400">{key}</div>
            <div className="text-lg font-semibold text-neutral-900 dark:text-white">
              {typeof value === 'number' ? value.toLocaleString('ru-RU') : String(value)}
            </div>
          </div>
        ))}
      </div>
    </div>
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
              <th key={col} className="text-left py-2 px-3 text-neutral-500 dark:text-neutral-400 font-medium">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.slice(0, 20).map((item, i) => (
            <tr key={i} className="border-b border-neutral-100 dark:border-neutral-800">
              {columns.map(col => (
                <td key={col} className="py-2 px-3 text-neutral-700 dark:text-neutral-300">
                  {typeof item[col] === 'number' ? (item[col] as number).toLocaleString('ru-RU') : String(item[col] ?? '')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function Reports() {
  const [selectedType, setSelectedType] = useState<string | null>(null)
  const [dateFrom, setDateFrom] = useState('')
  const [dateTo, setDateTo] = useState('')

  const { data: reportTypes } = useQuery<{ reports: ReportType[] }>({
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

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-neutral-900 dark:text-white">Отчёты</h1>
        <p className="text-neutral-500 dark:text-neutral-400 mt-1">
          Генерация отчётов по закупкам, качеству и KPI
        </p>
      </div>

      {/* Report type selection */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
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
        <div className="flex gap-4 items-end">
          <div>
            <label className="block text-sm text-neutral-500 dark:text-neutral-400 mb-1">С</label>
            <input
              type="date"
              value={dateFrom}
              onChange={e => setDateFrom(e.target.value)}
              className="px-3 py-2 border border-neutral-200 dark:border-neutral-700 rounded-lg bg-white dark:bg-neutral-800 text-neutral-900 dark:text-white"
            />
          </div>
          <div>
            <label className="block text-sm text-neutral-500 dark:text-neutral-400 mb-1">По</label>
            <input
              type="date"
              value={dateTo}
              onChange={e => setDateTo(e.target.value)}
              className="px-3 py-2 border border-neutral-200 dark:border-neutral-700 rounded-lg bg-white dark:bg-neutral-800 text-neutral-900 dark:text-white"
            />
          </div>
        </div>
      )}

      {/* Report content */}
      {isLoading && (
        <div className="flex items-center justify-center h-32">
          <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
        </div>
      )}

      {reportData && !isLoading && (
        <div className="bg-white dark:bg-neutral-900 rounded-lg border border-neutral-200 dark:border-neutral-700 p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-neutral-900 dark:text-white">{reportData.title}</h2>
            <span className="text-xs text-neutral-500 dark:text-neutral-400">
              Сгенерировано: {new Date(reportData.generated_at).toLocaleString('ru-RU')}
            </span>
          </div>

          <ReportSummary data={reportData} />
          {reportData.items && <ReportTable items={reportData.items} />}
        </div>
      )}
    </div>
  )
}
