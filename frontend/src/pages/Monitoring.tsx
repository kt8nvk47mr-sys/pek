import { useQuery } from '@tanstack/react-query'
import { Activity, Clock, AlertTriangle, Wifi, WifiOff } from 'lucide-react'
import { useWebSocket } from '../hooks/useWebSocket'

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

function MetricCard({ icon: Icon, label, value, color = 'text-neutral-900 dark:text-white' }: {
  icon: React.ElementType
  label: string
  value: string | number
  color?: string
}) {
  return (
    <div className="p-4 bg-white dark:bg-neutral-900 rounded-lg border border-neutral-200 dark:border-neutral-700">
      <div className="flex items-center gap-3">
        <div className="p-2 bg-neutral-100 dark:bg-neutral-800 rounded-lg">
          <Icon size={20} className="text-neutral-500 dark:text-neutral-400" />
        </div>
        <div>
          <div className="text-sm text-neutral-500 dark:text-neutral-400">{label}</div>
          <div className={`text-2xl font-bold ${color}`}>{value}</div>
        </div>
      </div>
    </div>
  )
}

function HealthCheck({ name, status }: { name: string; status: string }) {
  const isOk = status === 'ok'
  return (
    <div className="flex items-center justify-between p-3 bg-neutral-50 dark:bg-neutral-800 rounded-lg">
      <span className="text-sm font-medium text-neutral-700 dark:text-neutral-300">{name}</span>
      <span className={`px-2 py-0.5 rounded text-xs font-medium ${
        isOk ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' :
        'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'
      }`}>
        {isOk ? 'OK' : status}
      </span>
    </div>
  )
}

function WebSocketStatus({ connected }: { connected: boolean }) {
  return (
    <div className="flex items-center gap-2">
      {connected ? (
        <Wifi size={16} className="text-green-500" />
      ) : (
        <WifiOff size={16} className="text-red-500" />
      )}
      <span className="text-sm text-neutral-500 dark:text-neutral-400">
        {connected ? 'Подключено' : 'Отключено'}
      </span>
    </div>
  )
}

export default function Monitoring() {
  const { data: metrics, isLoading: metricsLoading } = useQuery<Metrics>({
    queryKey: ['metrics'],
    queryFn: () => fetch('/metrics').then(r => r.json()),
    refetchInterval: 5000,
  })

  const { data: health, isLoading: healthLoading } = useQuery<HealthStatus>({
    queryKey: ['health'],
    queryFn: () => fetch('/api/health').then(r => r.json()),
    refetchInterval: 30000,
  })

  const { connected } = useWebSocket({ channel: 'kpi' })

  const isLoading = metricsLoading || healthLoading

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-white">Мониторинг</h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            Метрики сервера, здоровье, WebSocket
          </p>
        </div>
        <WebSocketStatus connected={connected} />
      </div>

      {isLoading && (
        <div className="flex items-center justify-center h-32">
          <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
        </div>
      )}

      {/* Metrics */}
      {metrics && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <MetricCard icon={Activity} label="Всего запросов" value={metrics.request_count.toLocaleString('ru-RU')} />
          <MetricCard
            icon={AlertTriangle}
            label="Ошибок"
            value={metrics.error_count.toLocaleString('ru-RU')}
            color={metrics.error_count > 0 ? 'text-red-600 dark:text-red-400' : undefined}
          />
          <MetricCard icon={Clock} label="Средняя задержка" value={`${metrics.avg_latency_ms}ms`} />
          <MetricCard
            icon={Activity}
            label="Ошибка %"
            value={`${metrics.error_rate_pct}%`}
            color={metrics.error_rate_pct > 1 ? 'text-yellow-600 dark:text-yellow-400' : undefined}
          />
        </div>
      )}

      {/* Health checks */}
      {health && (
        <div className="bg-white dark:bg-neutral-900 rounded-lg border border-neutral-200 dark:border-neutral-700 p-6">
          <h2 className="text-lg font-semibold text-neutral-900 dark:text-white mb-4">Здоровье сервиса</h2>
          <div className="space-y-2">
            {Object.entries(health.checks).map(([name, status]) => (
              <HealthCheck key={name} name={name} status={status} />
            ))}
          </div>
          <div className="mt-4 flex items-center gap-4 text-sm text-neutral-500 dark:text-neutral-400">
            <span>Версия: {health.version}</span>
            {health.demo_mode && (
              <span className="px-2 py-0.5 bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400 rounded text-xs">
                Demo mode
              </span>
            )}
          </div>
        </div>
      )}

      {/* WebSocket channels */}
      {metrics?.websocket_channels && Object.keys(metrics.websocket_channels).length > 0 && (
        <div className="bg-white dark:bg-neutral-900 rounded-lg border border-neutral-200 dark:border-neutral-700 p-6">
          <h2 className="text-lg font-semibold text-neutral-900 dark:text-white mb-4">WebSocket каналы</h2>
          <div className="grid grid-cols-3 gap-4">
            {Object.entries(metrics.websocket_channels).map(([channel, count]) => (
              <div key={channel} className="p-3 bg-neutral-50 dark:bg-neutral-800 rounded-lg">
                <div className="text-sm text-neutral-500 dark:text-neutral-400">{channel}</div>
                <div className="text-lg font-bold text-neutral-900 dark:text-white">{count} клиентов</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
