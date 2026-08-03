import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { History, Play, ChevronLeft, ChevronRight, Calendar, BarChart3, TrendingUp, Trophy, Users, Lock } from 'lucide-react'
import { Card, PageHeader, Button, DataTable, type Column } from '../components/ui'

import firstTrainingIcon from '../assets/badges/first-training.svg'
import firstWinIcon from '../assets/badges/first-win.svg'
import score10Icon from '../assets/badges/score-10.svg'
import avg8PlusIcon from '../assets/badges/avg-8-plus.svg'
import allOpponentsIcon from '../assets/badges/all-opponents.svg'
import trainings10Icon from '../assets/badges/trainings-10.svg'
import trainings50Icon from '../assets/badges/trainings-50.svg'

const BADGE_ICONS: Record<string, string> = {
  first_training: firstTrainingIcon,
  first_win: firstWinIcon,
  score_10: score10Icon,
  avg_8_plus: avg8PlusIcon,
  all_opponents: allOpponentsIcon,
  trainings_10: trainings10Icon,
  trainings_50: trainings50Icon,
}

const BADGE_COLORS: Record<string, string> = {
  first_training: 'text-blue-600 dark:text-blue-400',
  first_win: 'text-green-600 dark:text-green-400',
  score_10: 'text-yellow-500 dark:text-yellow-400',
  avg_8_plus: 'text-purple-600 dark:text-purple-400',
  all_opponents: 'text-cyan-600 dark:text-cyan-400',
  trainings_10: 'text-orange-500 dark:text-orange-400',
  trainings_50: 'text-red-600 dark:text-red-400',
}

interface Badge {
  achievement_type: string
  name: string
  description: string
  unlocked: boolean
  unlocked_at: string | null
}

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

  const { data: achievementsData } = useQuery<{ achievements: Badge[] }>({
    queryKey: ['training-achievements'],
    queryFn: () => fetch('/api/negotiations/training/achievements').then((r) => r.json()),
  })

  const sessions = data?.sessions ?? []
  const opponents = opponentsData?.opponents ?? []
  const hasMore = sessions.length === PAGE_SIZE

  const scoreColor = (score: number) =>
    score >= 7 ? 'text-green-600 dark:text-green-400'
    : score >= 4 ? 'text-amber-600 dark:text-amber-400'
    : 'text-red-600 dark:text-red-400'

  const columns: Column<TrainingSession>[] = [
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
    <div className="p-6 sm:p-8">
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
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          {[
            { label: 'Всего тренировок', value: statsData.stats.total_sessions, icon: BarChart3, color: 'text-blue-600 dark:text-blue-400' },
            { label: 'Средний балл', value: statsData.stats.avg_score, icon: TrendingUp,
              color: statsData.stats.avg_score >= 7 ? 'text-green-600 dark:text-green-400'
                : statsData.stats.avg_score >= 4 ? 'text-amber-600 dark:text-amber-400'
                : 'text-red-600 dark:text-red-400' },
            { label: 'Лучшая оценка', value: statsData.stats.best_score, icon: Trophy, color: 'text-purple-600 dark:text-purple-400' },
            { label: 'Оппонентов', value: opponents.length, icon: Users, color: 'text-neutral-600 dark:text-neutral-400' },
          ].map(({ label, value, icon: Icon, color }) => (
            <Card key={label} className="p-5">
              <div className="flex items-start justify-between mb-3">
                <div className={`w-2 h-2 rounded-full ${color.replace('text-', 'bg-')}`} />
                <Icon className={`h-4 w-4 text-neutral-400 dark:text-neutral-600`} strokeWidth={1.5} />
              </div>
              <div className={`text-2xl font-bold tracking-tight ${color}`}>{value}</div>
              <div className="text-xs font-medium uppercase tracking-wide text-neutral-500 mt-1">{label}</div>
            </Card>
          ))}
        </div>
      )}

      {achievementsData?.achievements && (
        <Card className="mb-8 p-5">
          <h3 className="text-sm font-semibold text-neutral-900 dark:text-neutral-50 mb-4">Достижения</h3>
          <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-7 gap-3">
            {achievementsData.achievements.map((badge) => (
              <div
                key={badge.achievement_type}
                className={`flex flex-col items-center text-center p-3 rounded-lg transition-all ${
                  badge.unlocked
                    ? 'bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 shadow-sm'
                    : 'bg-neutral-50 dark:bg-neutral-800/50 opacity-60'
                }`}
                title={badge.unlocked ? `Получен: ${new Date(badge.unlocked_at!).toLocaleDateString('ru-RU')}` : badge.description}
              >
                {badge.unlocked ? (
                  <img src={BADGE_ICONS[badge.achievement_type]} alt={badge.name} className={`w-7 h-7 mb-2 ${BADGE_COLORS[badge.achievement_type]}`} />
                ) : (
                  <Lock className="w-7 h-7 mb-2 text-neutral-300 dark:text-neutral-600" />
                )}
                <span className="text-xs font-medium text-neutral-700 dark:text-neutral-300 leading-tight">{badge.name}</span>
                {badge.unlocked && badge.unlocked_at && (
                  <span className="text-[10px] text-neutral-400 mt-1">
                    {new Date(badge.unlocked_at).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' })}
                  </span>
                )}
                {!badge.unlocked && (
                  <span className="text-[10px] text-neutral-400 mt-1 line-clamp-2">{badge.description}</span>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}

      <Card className="mb-6 p-4">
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
          data={sessions}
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
