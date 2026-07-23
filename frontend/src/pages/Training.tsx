import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Send, Play, BarChart3, Bot, User } from 'lucide-react'
import { Card, PageHeader, Button, Input } from '../components/ui'

interface Opponent {
  id: number
  name: string
  company: string
}

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

interface Evaluation {
  tactic_score: number
  argument_score: number
  goal_achievement: number
  overall_score: number
  strengths: string
  improvements: string
  recommendations: string
}

export default function Training() {
  const [opponentId, setOpponentId] = useState<number | null>(null)
  const [scenario, setScenario] = useState('')
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null)

  const { data: opponentsData } = useQuery<{ opponents: Opponent[] }>({
    queryKey: ['opponents'],
    queryFn: () => fetch('/api/negotiations/opponents').then((r) => r.json()),
  })

  const opponents = opponentsData?.opponents ?? []

  const startSession = async () => {
    if (!opponentId || !scenario.trim()) return
    setLoading(true)
    try {
      const params = new URLSearchParams({
        opponent_id: String(opponentId),
        scenario: scenario.trim(),
      })
      const res = await fetch(`/api/negotiations/training/start?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.error) { alert(data.error); return }
      setSessionId(data.session_id)
      setMessages(data.messages.filter((m: { role: string; content: string }) => m.role !== 'system'))
      setEvaluation(null)
    } finally {
      setLoading(false)
    }
  }

  const sendMessage = async () => {
    if (!sessionId || !input.trim() || loading) return
    const userMsg = input.trim()
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: userMsg }])
    setLoading(true)
    try {
      const params = new URLSearchParams({ session_id: sessionId, user_message: userMsg })
      const res = await fetch(`/api/negotiations/training/continue?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.error) { alert(data.error); return }
      setMessages((prev) => [...prev, { role: 'assistant', content: data.reply }])
    } finally {
      setLoading(false)
    }
  }

  const evaluate = async () => {
    if (!sessionId || loading) return
    setLoading(true)
    try {
      const params = new URLSearchParams({ session_id: sessionId })
      const res = await fetch(`/api/negotiations/training/evaluate?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.error) { alert(data.error); return }
      setEvaluation(data.evaluation)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <PageHeader
        title="Тренировка переговоров"
        description="Виртуальный оппонент для практики"
      />

      {!sessionId ? (
        <Card className="p-6">
          <div className="space-y-4 max-w-lg">
            <div>
              <label className="block text-sm font-medium text-zinc-700 dark:text-zinc-300 mb-1">
                Оппонент
              </label>
              <select
                value={opponentId ?? ''}
                onChange={(e) => setOpponentId(Number(e.target.value) || null)}
                className="w-full px-3 py-2 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900"
              >
                <option value="">Выберите оппонента...</option>
                {opponents.map((o) => (
                  <option key={o.id} value={o.id}>
                    {o.name} — {o.company}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-zinc-700 dark:text-zinc-300 mb-1">
                Сценарий
              </label>
              <textarea
                value={scenario}
                onChange={(e) => setScenario(e.target.value)}
                rows={3}
                placeholder="Опишите ситуацию для тренировки..."
                className="w-full px-3 py-2 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900 resize-none"
              />
            </div>
            <Button onClick={startSession} disabled={!opponentId || !scenario.trim() || loading}>
              <Play className="w-4 h-4 mr-1" />
              Начать тренировку
            </Button>
          </div>
        </Card>
      ) : (
        <div className="space-y-4">
          <Card className="p-4">
            <div className="text-xs text-zinc-500 dark:text-zinc-400 mb-2">
              Сценарий: {scenario}
            </div>
            <div className="space-y-3 max-h-[500px] overflow-y-auto mb-4">
              {messages.map((msg, i) => (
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
              {loading && (
                <div className="flex justify-start">
                  <div className="bg-zinc-100 dark:bg-zinc-800 rounded-lg px-3 py-2 text-sm text-zinc-400">
                    Думаю...
                  </div>
                </div>
              )}
            </div>
            <div className="flex gap-2">
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                placeholder="Ваш ответ..."
                className="flex-1"
              />
              <Button onClick={sendMessage} disabled={!input.trim() || loading} size="sm">
                <Send className="w-4 h-4" />
              </Button>
              <Button onClick={evaluate} disabled={loading || messages.length < 2} variant="ghost" size="sm">
                <BarChart3 className="w-4 h-4 mr-1" />
                Оценить
              </Button>
            </div>
          </Card>

          {evaluation && (
            <Card className="p-6">
              <h3 className="text-lg font-semibold text-zinc-900 dark:text-zinc-100 mb-4">
                Результаты тренировки
              </h3>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-4">
                {[
                  { label: 'Тактики', value: evaluation.tactic_score },
                  { label: 'Аргументы', value: evaluation.argument_score },
                  { label: 'Достижение целей', value: evaluation.goal_achievement },
                  { label: 'Общая оценка', value: evaluation.overall_score },
                ].map(({ label, value }) => (
                  <div key={label} className="text-center">
                    <div className="text-2xl font-bold text-zinc-900 dark:text-zinc-100">{value}/10</div>
                    <div className="text-xs text-zinc-500">{label}</div>
                  </div>
                ))}
              </div>
              <div className="space-y-3 text-sm">
                <div>
                  <h4 className="font-medium text-green-700 dark:text-green-400">Сильные стороны</h4>
                  <p className="text-zinc-600 dark:text-zinc-400">{evaluation.strengths}</p>
                </div>
                <div>
                  <h4 className="font-medium text-amber-700 dark:text-amber-400">Области роста</h4>
                  <p className="text-zinc-600 dark:text-zinc-400">{evaluation.improvements}</p>
                </div>
                <div>
                  <h4 className="font-medium text-blue-700 dark:text-blue-400">Рекомендации</h4>
                  <p className="text-zinc-600 dark:text-zinc-400">{evaluation.recommendations}</p>
                </div>
              </div>
            </Card>
          )}
        </div>
      )}
    </div>
  )
}
