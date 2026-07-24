import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { History, Play, ChevronLeft, ChevronRight, Calendar, BarChart3, TrendingUp, Trophy, Users } from 'lucide-react'
import { Card, PageHeader, Button, DataTable, type Column } from '../components/ui'

interface TrainingSession {
  id: string
  opponent_id: number
  scenario: string
  score: number
  feedback: string | null
  created_at: string
}

interface TrainingStats {
  total_sessions: number
  avg_score: number
  best_score: number
  first_session: string | null
  last_session: string | null
}

interface Opponent {
  id: number
  name: string
  company: string
}

const PAGE_SIZE = 10

export default function TrainingHistory() {
  const [opponentFilter, setOpponentFilter] = useState<number | null>(null)
  const [page, setPage] = useState(0)

  const { data: opponentsData } = useQuery<{ opponents: Opponent[] }>({
    queryKey: ['opponents'],
    queryFn: () => fetch('/api/negotiations/opponents').then((r) => r.json()),
  })

  const { data: statsData } = useQuery<{ stats: TrainingStats | null }>({
    queryKey: ['training-stats', opponentFilter],
    queryFn: () => {
      const p = new URLSearchParams()
      if (opponentFilter) p.set('opponent_id', String(opponentFilter))
      return fetch(`/api/negotiations/training/stats?${p}`).then((r) => r.json())
    },
  })

  const params = new URLSearchParams({ limit: String(PAGE_SIZE), offset: String(page * PAGE_SIZE) })
  if (opponentFilter) params.set('opponent_id', String(opponentFilter))

  const { data } = useQuery<{ sessions: TrainingSession[] }>({
    queryKey: ['training-history', opponentFilter, page],
    queryFn: () => fetch(`/api/negotiations/training/history?${params}`).then((r) => r.json()),
  })

  const sessions = data?.sessions ?? []
  const opponents = opponentsData?.opponents ?? []
  const hasMore = sessions.length === PAGE_SIZE

  const scoreColor = (score: number) =>
    score >= 7 ? 'text-green-600 dark:text-green-400'
    : score >= 4 ? 'text-amber-600 dark:text-amber-400'
    : 'text-red-600 dark:text-red-400'

  const columns: Column<Record<string, unknown>>[] = [
    {
      key: 'created_at',
      label: 'Дата',
      sortable: true,
      render: (item) => {
        const d = new Date(String(item.created_at))
        return (
          <Link to={`/training/history/${item.id}`} className="inline-flex items-center gap-1.5 text-sm text-zinc-900 dark:text-zinc-100 hover:underline">
            <Calendar className="w-3.5 h-3.5 text-zinc-400" />
            {d.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric' })}
            <span className="text-zinc-400">{d.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })}</span>
          </Link>
        )
      },
    },
    {
      key: 'opponent_id',
      label: 'Оппонент',
      render: (item) => {
        const opp = opponents.find((o) => o.id === item.opponent_id)
        return opp ? (
          <Link to={`/negotiations/${opp.id}`} className="font-medium text-zinc-900 dark:text-zinc-100 hover:underline">
            {opp.name}
          </Link>
        ) : (
          <span className="text-zinc-400">—</span>
        )
      },
    },
    {
      key: 'scenario',
      label: 'Сценарий',
      render: (item) => (
        <span className="text-sm text-zinc-600 dark:text-zinc-400 line-clamp-1 max-w-xs block" title={String(item.scenario)}>
          {String(item.scenario || '—')}
        </span>
      ),
    },
    {
      key: 'score',
      label: 'Оценка',
      sortable: true,
      render: (item) => {
        const score = Number(item.score)
        return (
          <span className={`inline-flex items-center gap-1 font-semibold ${scoreColor(score)}`}>
            <BarChart3 className="w-3.5 h-3.5" />
            {score}
          </span>
        )
      },
    },
  ]

  return (
    <div>
      <PageHeader
        title="История тренировок"
        description="Завершённые сессии тренировок с оппонентами"
        action={
          <Link to="/training">
            <Button size="sm">
              <Play className="w-4 h-4 mr-1" />
              Новая тренировка
            </Button>
          </Link>
        }
      />

      {statsData?.stats && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
          {[
            { label: 'Всего тренировок', value: statsData.stats.total_sessions, icon: BarChart3, color: 'text-blue-600 dark:text-blue-400' },
            { label: 'Средний балл', value: statsData.stats.avg_score, icon: TrendingUp,
              color: statsData.stats.avg_score >= 7 ? 'text-green-600 dark:text-green-400'
                : statsData.stats.avg_score >= 4 ? 'text-amber-600 dark:text-amber-400'
                : 'text-red-600 dark:text-red-400' },
            { label: 'Лучшая оценка', value: statsData.stats.best_score, icon: Trophy, color: 'text-purple-600 dark:text-purple-400' },
            { label: 'Оппонентов', value: opponents.length, icon: Users, color: 'text-zinc-600 dark:text-zinc-400' },
          ].map(({ label, value, icon: Icon, color }) => (
            <Card key={label} className="p-4">
              <div className="flex items-center gap-3">
                <div className={`p-2 rounded-lg bg-zinc-50 dark:bg-zinc-800`}>
                  <Icon className={`w-5 h-5 ${color}`} />
                </div>
                <div>
                  <div className={`text-2xl font-bold ${color}`}>{value}</div>
                  <div className="text-xs text-zinc-500 dark:text-zinc-400">{label}</div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Card className="mb-4 p-3">
        <div className="flex items-center gap-3">
          <label className="text-sm text-zinc-600 dark:text-zinc-400">Оппонент:</label>
          <select
            value={opponentFilter ?? ''}
            onChange={(e) => { setOpponentFilter(Number(e.target.value) || null); setPage(0) }}
            className="px-3 py-1.5 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900"
          >
            <option value="">Все оппоненты</option>
            {opponents.map((o) => (
              <option key={o.id} value={o.id}>{o.name} — {o.company}</option>
            ))}
          </select>
        </div>
      </Card>

      <Card>
        <DataTable
          columns={columns}
          data={sessions as unknown as Record<string, unknown>[]}
          emptyIcon={<History className="w-8 h-8 text-zinc-300" />}
          emptyMessage="Нет завершённых тренировок"
        />
        {(page > 0 || hasMore) && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-zinc-100 dark:border-zinc-800">
            <Button
              variant="ghost"
              size="sm"
              disabled={page === 0}
              onClick={() => setPage((p) => p - 1)}
            >
              <ChevronLeft className="w-4 h-4 mr-1" />
              Назад
            </Button>
            <span className="text-sm text-zinc-500">Стр. {page + 1}</span>
            <Button
              variant="ghost"
              size="sm"
              disabled={!hasMore}
              onClick={() => setPage((p) => p + 1)}
            >
              Далее
              <ChevronRight className="w-4 h-4 ml-1" />
            </Button>
          </div>
        )}
      </Card>
    </div>
  )
}
