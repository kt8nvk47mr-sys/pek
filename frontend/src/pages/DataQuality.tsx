import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { AlertTriangle, CheckCircle, Info, XCircle } from 'lucide-react'

interface ValidationIssue {
  type: 'error' | 'warning' | 'info'
  column?: string
  message: string
}

interface TableValidation {
  table: string
  exists: boolean
  total_rows: number
  columns: number
  issues: ValidationIssue[]
  issue_count: number
  error_count: number
  warning_count: number
}

interface ValidationSummary {
  status: 'healthy' | 'degraded'
  tables_checked: number
  total_issues: number
  total_errors: number
  top_issues: ValidationIssue[]
}

function StatusBadge({ status }: { status: string }) {
  const colors = {
    healthy: 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400',
    degraded: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400',
  }
  return (
    <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors[status as keyof typeof colors] || colors.healthy}`}>
      {status === 'healthy' ? 'Здорово' : 'Проблемы'}
    </span>
  )
}

function IssueIcon({ type }: { type: string }) {
  switch (type) {
    case 'error': return <XCircle size={16} className="text-red-500" />
    case 'warning': return <AlertTriangle size={16} className="text-yellow-500" />
    default: return <Info size={16} className="text-blue-500" />
  }
}

function TableRow({ result }: { result: TableValidation }) {
  const [expanded, setExpanded] = useState(false)

  return (
    <div className="border border-neutral-200 dark:border-neutral-700 rounded-lg overflow-hidden">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between p-4 text-left hover:bg-neutral-50 dark:hover:bg-neutral-800/50"
      >
        <div className="flex items-center gap-3">
          {result.error_count > 0 ? (
            <XCircle size={20} className="text-red-500" />
          ) : result.warning_count > 0 ? (
            <AlertTriangle size={20} className="text-yellow-500" />
          ) : (
            <CheckCircle size={20} className="text-green-500" />
          )}
          <div>
            <div className="font-medium text-neutral-900 dark:text-white">{result.table}</div>
            <div className="text-sm text-neutral-500 dark:text-neutral-400">
              {result.total_rows} строк, {result.columns} колонок
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {result.error_count > 0 && (
            <span className="px-2 py-0.5 rounded text-xs bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400">
              {result.error_count} ошибок
            </span>
          )}
          {result.warning_count > 0 && (
            <span className="px-2 py-0.5 rounded text-xs bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400">
              {result.warning_count} предупреждений
            </span>
          )}
          {result.issue_count === 0 && (
            <span className="px-2 py-0.5 rounded text-xs bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400">
              OK
            </span>
          )}
        </div>
      </button>

      {expanded && result.issues.length > 0 && (
        <div className="border-t border-neutral-200 dark:border-neutral-700 p-4 space-y-2">
          {result.issues.map((issue, i) => (
            <div key={i} className="flex items-start gap-2 text-sm">
              <IssueIcon type={issue.type} />
              <span className="text-neutral-700 dark:text-neutral-300">
                {issue.column && <span className="font-mono text-neutral-500 dark:text-neutral-400">{issue.column}: </span>}
                {issue.message}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default function DataQuality() {
  const { data: summary, isLoading: summaryLoading } = useQuery<ValidationSummary>({
    queryKey: ['validationSummary'],
    queryFn: () => fetch('/api/validation/summary').then(r => r.json()),
  })

  const { data: allValidation, isLoading: allLoading } = useQuery<{ results: TableValidation[] }>({
    queryKey: ['validationAll'],
    queryFn: () => fetch('/api/validation/all').then(r => r.json()),
  })

  const isLoading = summaryLoading || allLoading

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-neutral-900 dark:text-white">Качество данных</h1>
        <p className="text-neutral-500 dark:text-neutral-400 mt-1">
          Валидация всех таблиц базы данных
        </p>
      </div>

      {/* Summary cards */}
      {summary && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-4 bg-white dark:bg-neutral-900 rounded-lg border border-neutral-200 dark:border-neutral-700">
            <div className="text-sm text-neutral-500 dark:text-neutral-400">Статус</div>
            <div className="mt-1"><StatusBadge status={summary.status} /></div>
          </div>
          <div className="p-4 bg-white dark:bg-neutral-900 rounded-lg border border-neutral-200 dark:border-neutral-700">
            <div className="text-sm text-neutral-500 dark:text-neutral-400">Таблиц проверено</div>
            <div className="mt-1 text-2xl font-bold text-neutral-900 dark:text-white">{summary.tables_checked}</div>
          </div>
          <div className="p-4 bg-white dark:bg-neutral-900 rounded-lg border border-neutral-200 dark:border-neutral-700">
            <div className="text-sm text-neutral-500 dark:text-neutral-400">Всего проблем</div>
            <div className="mt-1 text-2xl font-bold text-neutral-900 dark:text-white">{summary.total_issues}</div>
          </div>
          <div className="p-4 bg-white dark:bg-neutral-900 rounded-lg border border-neutral-200 dark:border-neutral-700">
            <div className="text-sm text-neutral-500 dark:text-neutral-400">Ошибок</div>
            <div className="mt-1 text-2xl font-bold text-red-600 dark:text-red-400">{summary.total_errors}</div>
          </div>
        </div>
      )}

      {/* Loading */}
      {isLoading && (
        <div className="flex items-center justify-center h-32">
          <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
        </div>
      )}

      {/* Table list */}
      {allValidation?.results && (
        <div className="space-y-3">
          {allValidation.results.map(result => (
            <TableRow key={result.table} result={result} />
          ))}
        </div>
      )}
    </div>
  )
}
