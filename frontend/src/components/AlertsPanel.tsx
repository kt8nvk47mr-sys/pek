import { useState, useCallback } from 'react'
import { useAlerts, useAlertsSummary, useWebSocket } from '../hooks'

const SEVERITY_CONFIG: Record<string, { color: string; bg: string; icon: string }> = {
  critical: { color: 'text-red-600 dark:text-red-400', bg: 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800', icon: '🔴' },
  warning: { color: 'text-amber-600 dark:text-amber-400', bg: 'bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-800', icon: '🟡' },
  info: { color: 'text-blue-600 dark:text-blue-400', bg: 'bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800', icon: '🔵' },
}

const TYPE_LABELS: Record<string, string> = {
  inventory_low: 'Склад',
  delivery_delayed: 'Логистика',
  price_deviation: 'Цена',
}

export default function AlertsPanel() {
  const [open, setOpen] = useState(false)

  const { data: summary, refetch: refetchSummary } = useAlertsSummary()
  const { data: alerts, refetch: refetchAlerts } = useAlerts()

  const handleAlertMessage = useCallback(() => {
    refetchAlerts()
    refetchSummary()
  }, [refetchAlerts, refetchSummary])

  // Live alerts via WebSocket
  useWebSocket({
    channel: 'alerts',
    onMessage: handleAlertMessage,
  })
  const alertList = (alerts ?? []) as Array<{ id: string; severity: string; type: string; title: string; message: string }>

  const summaryData = summary as { critical?: number; warning?: number; total?: number } | undefined
  const criticalCount = summaryData?.critical ?? 0
  const hasAlerts = (summaryData?.total ?? 0) > 0

  return (
    <div className="relative">
      {/* Bell button */}
      <button
        onClick={() => setOpen(!open)}
        className={`relative p-2 rounded-lg text-zinc-400 hover:text-white hover:bg-zinc-700/50 transition-all duration-200 active:scale-95`}
        aria-label={`Уведомления${hasAlerts ? ` (${summaryData!.total})` : ''}`}
      >
        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
        </svg>
        {hasAlerts && (
          <span className={`absolute -top-0.5 -right-0.5 w-4 h-4 rounded-full text-[10px] font-bold flex items-center justify-center text-white ${
            criticalCount > 0 ? 'bg-red-500' : 'bg-amber-500'
          }`}>
            {summaryData!.total}
          </span>
        )}
      </button>

      {/* Dropdown */}
      {open && (
        <>
          <div className="fixed inset-0 z-40" onClick={() => setOpen(false)} />
          <div className="absolute right-0 top-full mt-2 z-50 w-[400px] max-w-[calc(100vw-2rem)] max-h-[500px] bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-600 rounded-2xl shadow-2xl overflow-hidden origin-top-right">
            {/* Header */}
            <div className="px-5 py-4 border-b border-zinc-100 dark:border-zinc-700">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-zinc-800 dark:text-zinc-100">Уведомления</h3>
                {summaryData && (
                  <div className="flex gap-2 text-xs">
                    {(summaryData.critical ?? 0) > 0 && (
                      <span className="px-2 py-0.5 bg-red-100 dark:bg-red-900/30 text-red-600 dark:text-red-400 rounded-full font-medium">
                        {summaryData.critical} крит.
                      </span>
                    )}
                    {(summaryData.warning ?? 0) > 0 && (
                      <span className="px-2 py-0.5 bg-amber-100 dark:bg-amber-900/30 text-amber-600 dark:text-amber-400 rounded-full font-medium">
                        {summaryData.warning} предупр.
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>

            {/* Alert list */}
            <div className="overflow-auto max-h-[400px] divide-y divide-zinc-100 dark:divide-zinc-700">
              {alertList.length === 0 ? (
                <div className="p-8 text-center">
                  <div className="text-3xl mb-2">✅</div>
                  <p className="text-sm text-zinc-500 dark:text-zinc-400">Нет активных уведомлений</p>
                </div>
              ) : (
                alertList.map((alert) => {
                  const config = SEVERITY_CONFIG[alert.severity] || SEVERITY_CONFIG.info
                  return (
                    <div
                      key={alert.id}
                      className={`px-5 py-3 border-l-4 ${config.bg} hover:bg-zinc-50 dark:hover:bg-zinc-700/50 transition-colors duration-150`}
                    >
                      <div className="flex items-start gap-2">
                        <span className="text-sm mt-0.5 transition-transform duration-200 hover:scale-125">{config.icon}</span>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <span className={`text-xs font-medium px-1.5 py-0.5 rounded ${
                              alert.severity === 'critical' ? 'bg-red-100 dark:bg-red-900/30 text-red-600 dark:text-red-400' :
                              alert.severity === 'warning' ? 'bg-amber-100 dark:bg-amber-900/30 text-amber-600 dark:text-amber-400' :
                              'bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400'
                            }`}>
                              {TYPE_LABELS[alert.type] || alert.type}
                            </span>
                            <p className="text-sm font-medium text-zinc-800 dark:text-zinc-200 truncate">
                              {alert.title}
                            </p>
                          </div>
                          <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-1">
                            {alert.message}
                          </p>
                        </div>
                      </div>
                    </div>
                  )
                })
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
