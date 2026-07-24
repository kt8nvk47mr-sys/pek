import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Trophy, TrendingUp, BarChart3, Zap, ArrowLeft, Lock, Flame, Shield } from 'lucide-react'
import { Card, PageHeader } from '../components/ui'

interface GamificationProgress {
  level: number
  experience: number
  next_level_experience: number
  progress_to_next: number
  total_sessions: number
  avg_score: number
  achievements: { id: number; achievement_type: string; achievement_name: string; points: number }[]
  total_achievement_points: number
}

interface Achievement {
  type: string
  name: string
  description: string
  points: number
  unlocked: boolean
}

const ACHIEVEMENT_CATEGORIES = [
  { key: 'sessions', label: 'Тренировки', icon: BarChart3, types: ['first_session', 'sessions_5', 'sessions_10', 'sessions_25', 'sessions_50'] },
  { key: 'scores', label: 'Оценки', icon: TrendingUp, types: ['score_7', 'score_9', 'score_10'] },
  { key: 'styles', label: 'Стили', icon: Shield, types: ['style_aggressive', 'style_collaborative', 'style_mixed', 'all_styles'] },
  { key: 'streaks', label: 'Серии', icon: Flame, types: ['streak_3', 'streak_5'] },
]

const LEVEL_NAMES: Record<number, string> = {
  1: 'Новичок', 2: 'Новичок',
  3: 'Практикант', 4: 'Практикант', 5: 'Практикант',
  6: 'Опытный', 7: 'Опытный', 8: 'Опытный', 9: 'Опытный', 10: 'Опытный',
  11: 'Мастер', 12: 'Мастер', 13: 'Мастер', 14: 'Мастер', 15: 'Мастер',
  16: 'Эксперт', 17: 'Эксперт', 18: 'Эксперт', 19: 'Эксперт', 20: 'Эксперт',
}

export default function Gamification() {
  const { data, isLoading } = useQuery<GamificationProgress>({
    queryKey: ['gamification-progress'],
    queryFn: () => fetch('/api/negotiations/gamification/progress').then((r) => r.json()),
  })

  const { data: achData } = useQuery<{ achievements: Achievement[] }>({
    queryKey: ['gamification-achievements'],
    queryFn: () => fetch('/api/negotiations/gamification/achievements').then((r) => r.json()),
  })

  const { data: lbData } = useQuery<{ leaderboard: { opponent_id: number; opponent_name: string; company: string; sessions: number; avg_score: number; best_score: number }[] }>({
    queryKey: ['training-leaderboard'],
    queryFn: () => fetch('/api/negotiations/training/leaderboard').then((r) => r.json()),
  })

  const { data: opponentsData } = useQuery<{ opponents: { id: number; negotiation_style: string | null }[] }>({
    queryKey: ['opponents'],
    queryFn: () => fetch('/api/negotiations/opponents').then((r) => r.json()),
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
      </div>
    )
  }

  const progress = data ?? { level: 1, experience: 0, next_level_experience: 50, progress_to_next: 0, total_sessions: 0, avg_score: 0, achievements: [], total_achievement_points: 0 }
  const levelName = LEVEL_NAMES[progress.level] ?? 'Эксперт'
  const progressPercent = progress.next_level_experience > 0
    ? Math.round((progress.progress_to_next / (progress.next_level_experience - (progress.next_level_experience - progress.progress_to_next))) * 100)
    : 100
  const expInLevel = progress.progress_to_next
  const expForNext = progress.next_level_experience - (progress.next_level_experience - progress.progress_to_next)

  return (
    <div>
      <PageHeader
        title="Геймификация"
        description="Ваш прогресс в тренировках переговоров"
        action={
          <Link to="/training" className="text-sm text-zinc-500 hover:text-zinc-900 dark:hover:text-zinc-100 inline-flex items-center gap-1">
            <ArrowLeft className="w-4 h-4" />
            Тренировки
          </Link>
        }
      />

      <Card className="p-6 mb-4">
        <div className="flex items-center gap-6">
          <div className="flex-shrink-0 w-20 h-20 rounded-2xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
            <span className="text-3xl font-bold text-white">{progress.level}</span>
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-baseline gap-2 mb-1">
              <h2 className="text-xl font-bold text-zinc-900 dark:text-zinc-100">{levelName}</h2>
              <span className="text-sm text-zinc-500 dark:text-zinc-400">Уровень {progress.level}</span>
            </div>
            <div className="flex items-center gap-3 text-sm text-zinc-500 dark:text-zinc-400 mb-2">
              <span className="inline-flex items-center gap-1"><Zap className="w-3.5 h-3.5" />{progress.experience} XP</span>
              <span>·</span>
              <span>{expInLevel} / {expForNext} до следующего</span>
            </div>
            <div className="w-full bg-zinc-100 dark:bg-zinc-800 rounded-full h-2.5">
              <div
                className="h-2.5 rounded-full bg-gradient-to-r from-blue-500 to-purple-600 transition-all"
                style={{ width: `${Math.min(progressPercent, 100)}%` }}
              />
            </div>
          </div>
        </div>
      </Card>

      <div className="grid grid-cols-3 gap-4 mb-4">
        {[
          { label: 'Тренировок', value: progress.total_sessions, icon: BarChart3, color: 'text-blue-600 dark:text-blue-400' },
          { label: 'Средний балл', value: progress.avg_score, icon: TrendingUp,
            color: progress.avg_score >= 7 ? 'text-green-600 dark:text-green-400'
              : progress.avg_score >= 4 ? 'text-amber-600 dark:text-amber-400'
              : 'text-red-600 dark:text-red-400' },
          { label: 'Очков ачивок', value: progress.total_achievement_points, icon: Trophy, color: 'text-purple-600 dark:text-purple-400' },
        ].map(({ label, value, icon: Icon, color }) => (
          <Card key={label} className="p-4 text-center">
            <Icon className={`w-5 h-5 mx-auto mb-1 ${color}`} />
            <div className={`text-2xl font-bold ${color}`}>{value}</div>
            <div className="text-xs text-zinc-500 dark:text-zinc-400">{label}</div>
          </Card>
        ))}
      </div>

      {achData?.achievements && (
        <Card className="p-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-zinc-500 dark:text-zinc-400">
              Ачивки ({achData.achievements.filter((a) => a.unlocked).length} из {achData.achievements.length})
            </h3>
          </div>
          <div className="space-y-4">
            {ACHIEVEMENT_CATEGORIES.map(({ key, label, icon: CatIcon, types }) => {
              const cats = achData.achievements.filter((a) => types.includes(a.type))
              if (cats.length === 0) return null
              return (
                <div key={key}>
                  <div className="flex items-center gap-1.5 mb-2">
                    <CatIcon className="w-3.5 h-3.5 text-zinc-400" />
                    <span className="text-xs font-medium text-zinc-500 dark:text-zinc-400 uppercase tracking-wide">{label}</span>
                  </div>
                  <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
                    {cats.map((a) => (
                      <div
                        key={a.type}
                        className={`relative p-3 rounded-lg border text-center transition ${
                          a.unlocked
                            ? 'bg-amber-50 dark:bg-amber-900/10 border-amber-200 dark:border-amber-800'
                            : 'bg-zinc-50 dark:bg-zinc-800/50 border-zinc-200 dark:border-zinc-700 opacity-60'
                        }`}
                      >
                        {!a.unlocked && (
                          <Lock className="absolute top-2 right-2 w-3 h-3 text-zinc-400" />
                        )}
                        <Trophy className={`w-5 h-5 mx-auto mb-1 ${a.unlocked ? 'text-amber-500' : 'text-zinc-400'}`} />
                        <div className="text-xs font-medium text-zinc-800 dark:text-zinc-200">{a.name}</div>
                        <div className="text-[10px] text-zinc-500 dark:text-zinc-400 mt-0.5">{a.description}</div>
                        <div className={`text-[10px] font-semibold mt-1 ${a.unlocked ? 'text-amber-600 dark:text-amber-400' : 'text-zinc-400'}`}>+{a.points}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )
            })}
          </div>
        </Card>
      )}

      {lbData?.leaderboard && lbData.leaderboard.length > 0 && (
        <Card className="p-4">
          <h3 className="text-sm font-medium text-zinc-500 dark:text-zinc-400 mb-3">Лидерборд</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-zinc-100 dark:border-zinc-800">
                  <th className="text-left py-2 px-2 text-xs font-medium text-zinc-500 dark:text-zinc-400 w-10">#</th>
                  <th className="text-left py-2 px-2 text-xs font-medium text-zinc-500 dark:text-zinc-400">Оппонент</th>
                  <th className="text-left py-2 px-2 text-xs font-medium text-zinc-500 dark:text-zinc-400">Стиль</th>
                  <th className="text-center py-2 px-2 text-xs font-medium text-zinc-500 dark:text-zinc-400">Тренировок</th>
                  <th className="text-center py-2 px-2 text-xs font-medium text-zinc-500 dark:text-zinc-400">Средний</th>
                  <th className="text-center py-2 px-2 text-xs font-medium text-zinc-500 dark:text-zinc-400">Лучший</th>
                </tr>
              </thead>
              <tbody>
                {lbData.leaderboard.map((row, i) => {
                  const style = opponentsData?.opponents.find((o) => o.id === row.opponent_id)?.negotiation_style
                  const medal = i === 0 ? '🥇' : i === 1 ? '🥈' : i === 2 ? '🥉' : null
                  return (
                    <tr key={row.opponent_id} className="border-b border-zinc-50 dark:border-zinc-800/50 last:border-0">
                      <td className="py-2 px-2 font-medium text-zinc-500">{medal ?? (i + 1)}</td>
                      <td className="py-2 px-2 font-medium text-zinc-900 dark:text-zinc-100">{row.opponent_name}</td>
                      <td className="py-2 px-2">
                        {style && (
                          <span className={`inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-medium ${
                            style === 'aggressive' ? 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'
                            : style === 'passive' ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400'
                            : style === 'collaborative' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400'
                            : 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400'
                          }`}>
                            {style === 'aggressive' ? 'Агрессивный' : style === 'passive' ? 'Пассивный' : style === 'collaborative' ? 'Коллаборативный' : 'Смешанный'}
                          </span>
                        )}
                      </td>
                      <td className="py-2 px-2 text-center text-zinc-600 dark:text-zinc-400">{row.sessions}</td>
                      <td className="py-2 px-2 text-center">
                        <span className={`font-semibold ${
                          row.avg_score >= 7 ? 'text-green-600 dark:text-green-400'
                          : row.avg_score >= 4 ? 'text-amber-600 dark:text-amber-400'
                          : 'text-red-600 dark:text-red-400'
                        }`}>{row.avg_score}</span>
                      </td>
                      <td className="py-2 px-2 text-center font-semibold text-zinc-900 dark:text-zinc-100">{row.best_score}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  )
}
