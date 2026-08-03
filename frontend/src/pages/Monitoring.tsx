import { useQuery } from '@tanstack/react-query'
import { Activity, Clock, AlertTriangle, Wifi, WifiOff } from 'lucide-react'
import { useWebSocket } from '../hooks/useWebSocket'
import { Card, Badge, PageHeader } from '../components/ui'
import KPICard from '../components/KPICard'
import ErrorState from '../components/shared/ErrorState'

interface Metrics {
  request_count: number
  error_count: number
  error_rate_pct: number
  avg_latency_ms: number
  total_latency_ms: number
  websocket_channels: Record<string, number>
}

interface HealthStatus {
  status: string
  checks: Record<string, string>
  version: string
  demo_mode: boolean
}

function HealthCheck({ name, status }: { name: string; status: string }) {
  const isOk = status === 'ok'
  return (
    <div className="flex items-center justify-between p-3 bg-neutral-50 dark:bg-neutral-800/50 rounded-lg">
      <span className="text-sm font-medium text-neutral-700 dark:text-neutral-300">{name}</span>
      <Badge variant={isOk ? 'success' : 'error'}>
        {isOk ? 'OK' : status}
      </Badge>
    </div>
  )
}

export default function Monitoring() {
  const { data: metrics, isLoading: metricsLoading, isError: metricsError, refetch: refetchMetrics } = useQuery<Metrics>({
    queryKey: ['metrics'],
    queryFn: () => fetch('/metrics').then(r => r.json()),
    refetchInterval: 5000,
  })

  const { data: health, isLoading: healthLoading, isError: healthError, refetch: refetchHealth } = useQuery<HealthStatus>({
    queryKey: ['health'],
    queryFn: () => fetch('/api/health').then(r => r.json()),
    refetchInterval: 30000,
  })

  const { connected } = useWebSocket({ channel: 'kpi' })

  const isLoading = metricsLoading || healthLoading

  if (metricsError && healthError) {
    return (
      <div className="p-6 sm:p-8">
        <PageHeader title="Мониторинг" description="Метрики сервера, здоровье, WebSocket" />
        <ErrorState
          message="Не удалось загрузить данные мониторинга"
          onRetry={() => { refetchMetrics(); refetchHealth() }}
        />
      </div>
    )
  }

  return (
    <div className="p-6 sm:p-8 space-y-6">
      <PageHeader
        title="Мониторинг"
        description="Метрики сервера, здоровье, WebSocket"
        action={
          <div className="flex items-center gap-2">
            {connected ? (
              <Wifi size={16} className="text-emerald-500" />
            ) : (
              <WifiOff size={16} className="text-neutral-400" />
            )}
            <span className="text-sm text-neutral-500 dark:text-neutral-400">
              {connected ? 'Подключено' : 'Отключено'}
            </span>
          </div>
        }
      />

      {isLoading && (
        <div className="flex items-center justify-center h-32">
          <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
        </div>
      )}

      {/* Metrics */}
      {metrics && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <KPICard icon={Activity} title="Всего запросов" value={metrics.request_count.toLocaleString('ru-RU')} color="blue" />
          <KPICard
            icon={AlertTriangle}
            title="Ошибок"
            value={metrics.error_count.toLocaleString('ru-RU')}
            color={metrics.error_count > 0 ? 'red' : 'emerald'}
            danger={metrics.error_count > 0}
          />
          <KPICard icon={Clock} title="Средняя задержка" value={`${metrics.avg_latency_ms}ms`} color="amber" />
          <KPICard
            icon={Activity}
            title="Ошибка %"
            value={`${metrics.error_rate_pct}%`}
            color={metrics.error_rate_pct > 1 ? 'red' : 'emerald'}
            danger={metrics.error_rate_pct > 1}
          />
        </div>
      )}

      {/* Health checks */}
      {health && (
        <Card className="p-6">
          <h2 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">Здоровье сервиса</h2>
          <div className="space-y-2">
            {Object.entries(health.checks).map(([name, status]) => (
              <HealthCheck key={name} name={name} status={status} />
            ))}
          </div>
          <div className="mt-4 flex items-center gap-3">
            <span className="text-xs text-neutral-500 dark:text-neutral-400">Версия: {health.version}</span>
            {health.demo_mode && <Badge variant="warning">Demo mode</Badge>}
          </div>
        </Card>
      )}

      {/* WebSocket channels */}
      {metrics?.websocket_channels && Object.keys(metrics.websocket_channels).length > 0 && (
        <Card className="p-6">
          <h2 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">WebSocket каналы</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
            {Object.entries(metrics.websocket_channels).map(([channel, count]) => (
              <div key={channel} className="p-3 bg-neutral-50 dark:bg-neutral-800/50 rounded-lg">
                <div className="text-xs text-neutral-500 dark:text-neutral-400">{channel}</div>
                <div className="text-lg font-semibold text-slate-800 dark:text-slate-100">{count} клиентов</div>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  )
}
