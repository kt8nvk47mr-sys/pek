import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, Bot, User, Play } from 'lucide-react'
import { Card, PageHeader, Button } from '../components/ui'

interface SessionDetail {
  id: string
  opponent_id: number
  opponent_name: string
  scenario: string
  score: number
  feedback: {
    tactic_score: number
    argument_score: number
    goal_achievement: number
    overall_score: number
    strengths: string
    improvements: string
    recommendations: string
  } | null
  messages: { role: string; content: string }[]
  created_at: string
}

export default function TrainingHistoryDetail() {
  const { id } = useParams<{ id: string }>()

  const { data, isLoading } = useQuery<{ session: SessionDetail }>({
    queryKey: ['training-session', id],
    queryFn: () => fetch(`/api/negotiations/training/history/${id}`).then((r) => r.json()),
    enabled: !!id,
  })

  const session = data?.session

  const scoreColor = (score: number) =>
    score >= 7 ? 'text-green-600 dark:text-green-400'
    : score >= 4 ? 'text-amber-600 dark:text-amber-400'
    : 'text-red-600 dark:text-red-400'

  const scoreBarColor = (score: number) =>
    score >= 7 ? 'bg-green-500' : score >= 4 ? 'bg-amber-500' : 'bg-red-500'

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
      </div>
    )
  }

  if (!session) {
    return (
      <div>
        <PageHeader title="Сессия не найдена" />
        <Link to="/training/history" className="text-sm text-blue-600 hover:underline">← К истории</Link>
      </div>
    )
  }

  const feedback = session.feedback

  return (
    <div className="p-6 sm:p-8">
      <PageHeader
        title={`Тренировка с ${session.opponent_name}`}
        description={new Date(session.created_at).toLocaleDateString('ru-RU', {
          day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit',
        })}
        action={
          <div className="flex gap-2">
            <Link to={`/training?opponent=${session.opponent_id}`}>
              <Button size="sm" variant="ghost">
                <Play className="w-4 h-4 mr-1" />
                Повторить
              </Button>
            </Link>
            <Link to="/training/history" className="text-sm text-zinc-500 hover:text-zinc-900 dark:hover:text-zinc-100 inline-flex items-center gap-1">
              <ArrowLeft className="w-4 h-4" />
              Назад
            </Link>
          </div>
        }
      />

      <Card className="mb-4 p-4">
        <h3 className="text-sm font-medium text-zinc-500 dark:text-zinc-400 mb-2">Сценарий</h3>
        <p className="text-sm text-zinc-700 dark:text-zinc-300">{session.scenario}</p>
      </Card>

      {feedback && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
          {[
            { label: 'Тактики', value: feedback.tactic_score },
            { label: 'Аргументы', value: feedback.argument_score },
            { label: 'Достижение целей', value: feedback.goal_achievement },
            { label: 'Общая оценка', value: feedback.overall_score },
          ].map(({ label, value }) => (
            <Card key={label} className="p-4 text-center">
              <div className={`text-3xl font-bold ${scoreColor(value)}`}>{value}</div>
              <div className="text-xs text-zinc-500 mt-1">{label}</div>
              <div className="w-full bg-zinc-100 dark:bg-zinc-800 rounded-full h-1.5 mt-2">
                <div className={`h-1.5 rounded-full ${scoreBarColor(value)}`} style={{ width: `${value * 10}%` }} />
              </div>
            </Card>
          ))}
        </div>
      )}

      {feedback && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-4">
          <Card className="p-4">
            <h4 className="text-sm font-medium text-green-700 dark:text-green-400 mb-2">Сильные стороны</h4>
            <p className="text-sm text-zinc-600 dark:text-zinc-400">{feedback.strengths}</p>
          </Card>
          <Card className="p-4">
            <h4 className="text-sm font-medium text-amber-700 dark:text-amber-400 mb-2">Области роста</h4>
            <p className="text-sm text-zinc-600 dark:text-zinc-400">{feedback.improvements}</p>
          </Card>
          <Card className="p-4">
            <h4 className="text-sm font-medium text-blue-700 dark:text-blue-400 mb-2">Рекомендации</h4>
            <p className="text-sm text-zinc-600 dark:text-zinc-400">{feedback.recommendations}</p>
          </Card>
        </div>
      )}

      <Card className="p-4">
        <h3 className="text-sm font-medium text-zinc-500 dark:text-zinc-400 mb-3">Чат-лог</h3>
        <div className="space-y-3 max-h-[600px] overflow-y-auto">
          {session.messages.map((msg, i) => (
            <div key={i} className={`flex gap-2 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[75%] rounded-lg px-3 py-2 text-sm ${
                msg.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-zinc-100 dark:bg-zinc-800 text-zinc-900 dark:text-zinc-100'
              }`}>
                <div className="flex items-center gap-1 mb-1 opacity-70">
                  {msg.role === 'user' ? <User className="w-3 h-3" /> : <Bot className="w-3 h-3" />}
                  <span className="text-xs">{msg.role === 'user' ? 'Вы' : 'Оппонент'}</span>
                </div>
                {msg.content}
              </div>
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}
