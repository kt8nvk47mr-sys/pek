import { useState, useRef, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Send, Play, BarChart3, Bot, User, Lightbulb, RotateCcw, History, Trophy, Volume2, Loader2 } from 'lucide-react'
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

const SCENARIO_PRESETS = [
  { label: 'Пересмотр цены', value: 'Поставщик предлагает новый тариф на пек, выше рыночного на 15%. Нужно договориться о скидке или альтернативных условиях.' },
  { label: 'Срыв поставки', value: 'Поставщик задерживает поставку кокса на 2 недели. Нужно добиться компенсации и гарантировать сроки.' },
  { label: 'Новый контракт', value: 'Переговоры о долгосрочном контракте на глинозём. Объём 5000 тонн в месяц на год. Нужна лучшая цена и условия.' },
  { label: 'Качество', value: 'Поставщик прислал партию КУП с превышением зольности. Нужно решить: принять со скидкой или вернуть.' },
]

export default function Training() {
  const [opponentId, setOpponentId] = useState<number | null>(null)
  const [scenario, setScenario] = useState('')
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null)
  const [hint, setHint] = useState<string | null>(null)
  const [hintLoading, setHintLoading] = useState(false)
  const [voice, setVoice] = useState<'male' | 'female'>('male')
  const [autoPlay, setAutoPlay] = useState(false)
  const [speakingIdx, setSpeakingIdx] = useState<number | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const { data: opponentsData } = useQuery<{ opponents: Opponent[] }>({
    queryKey: ['opponents'],
    queryFn: () => fetch('/api/negotiations/opponents').then((r) => r.json()),
  })

  const opponents = opponentsData?.opponents ?? []

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  useEffect(() => {
    if (!autoPlay || messages.length === 0) return
    const last = messages[messages.length - 1]
    if (last.role === 'assistant' && speakingIdx === null) {
      speak(last.content, messages.length - 1)
    }
  }, [messages, autoPlay])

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
      setHint(null)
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

  const getHint = async () => {
    if (!sessionId || !opponentId || hintLoading) return
    setHintLoading(true)
    try {
      const params = new URLSearchParams({
        session_id: sessionId,
        opponent_id: String(opponentId),
      })
      const res = await fetch(`/api/negotiations/training/hint?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.hint) setHint(data.hint)
    } finally {
      setHintLoading(false)
    }
  }

  const resetSession = () => {
    setSessionId(null)
    setMessages([])
    setEvaluation(null)
    setHint(null)
    setScenario('')
  }

  const speak = async (text: string, idx: number) => {
    if (speakingIdx !== null) return
    setSpeakingIdx(idx)
    try {
      const params = new URLSearchParams({ text, voice })
      const res = await fetch(`/api/negotiations/tts/synthesize?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.error) { alert('Озвучка недоступна: ' + data.error); return }
      const audio = new Audio(`/api/negotiations/tts/audio?path=${encodeURIComponent(data.audio_path)}`)
      audio.onended = () => setSpeakingIdx(null)
      audio.onerror = () => setSpeakingIdx(null)
      await audio.play()
    } catch {
      setSpeakingIdx(null)
    }
  }

  return (
    <div>
      <PageHeader
        title="Тренировка переговоров"
        description="Виртуальный оппонент для практики"
        action={
          <div className="flex items-center gap-3">
            <Link to="/training/history" className="inline-flex items-center gap-1.5 text-sm text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-100">
              <History className="w-4 h-4" />
              История
            </Link>
            <Link to="/gamification" className="inline-flex items-center gap-1.5 text-sm text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-100">
              <Trophy className="w-4 h-4" />
              Геймификация
            </Link>
          </div>
        }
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
                Шаблоны сценариев
              </label>
              <div className="flex flex-wrap gap-2">
                {SCENARIO_PRESETS.map((preset) => (
                  <button
                    key={preset.label}
                    onClick={() => setScenario(preset.value)}
                    className="px-3 py-1.5 text-xs font-medium rounded-full border border-zinc-200 dark:border-zinc-700 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-50 dark:hover:bg-zinc-800 transition-colors"
                  >
                    {preset.label}
                  </button>
                ))}
              </div>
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

            <div>
              <label className="block text-sm font-medium text-zinc-700 dark:text-zinc-300 mb-1">
                Голос оппонента
              </label>
              <div className="flex gap-2">
                {(['male', 'female'] as const).map((v) => (
                  <button
                    key={v}
                    onClick={() => setVoice(v)}
                    className={`px-3 py-1.5 text-xs font-medium rounded-lg border transition-colors ${
                      voice === v
                        ? 'bg-blue-100 dark:bg-blue-900/30 border-blue-300 dark:border-blue-700 text-blue-700 dark:text-blue-400'
                        : 'border-zinc-200 dark:border-zinc-700 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-50 dark:hover:bg-zinc-800'
                    }`}
                  >
                    {v === 'male' ? 'Дмитрий (м)' : 'Светлана (ж)'}
                  </button>
                ))}
              </div>
            </div>

            <Button onClick={startSession} disabled={!opponentId || !scenario.trim() || loading}>
              <Play className="w-4 h-4 mr-1" />
              Начать тренировку
            </Button>
          </div>
        </Card>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="text-xs text-zinc-500 dark:text-zinc-400">
              Сценарий: {scenario.slice(0, 100)}{scenario.length > 100 ? '...' : ''}
            </div>
            <div className="flex items-center gap-2">
              <label className="inline-flex items-center gap-1.5 text-xs text-zinc-500 dark:text-zinc-400 cursor-pointer">
                <input
                  type="checkbox"
                  checked={autoPlay}
                  onChange={(e) => setAutoPlay(e.target.checked)}
                  className="rounded border-zinc-300 dark:border-zinc-600"
                />
                <Volume2 className="w-3 h-3" />
                Автоозвучка
              </label>
              <Button variant="ghost" size="sm" onClick={resetSession}>
                <RotateCcw className="w-3.5 h-3.5 mr-1" />
                Новая сессия
              </Button>
            </div>
          </div>

          <Card className="p-4">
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
                    {msg.role === 'assistant' && (
                      <button
                        onClick={() => speak(msg.content, i)}
                        disabled={speakingIdx !== null}
                        className="ml-2 inline-flex items-center opacity-50 hover:opacity-100 transition"
                        title="Озвучить"
                      >
                        {speakingIdx === i ? (
                          <Loader2 className="w-3 h-3 animate-spin" />
                        ) : (
                          <Volume2 className="w-3 h-3" />
                        )}
                      </button>
                    )}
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
              <div ref={messagesEndRef} />
            </div>

            {hint && (
              <div className="mb-3 p-3 bg-amber-50 dark:bg-amber-900/10 border border-amber-200 dark:border-amber-800 rounded-lg">
                <div className="flex items-start gap-2">
                  <Lightbulb className="w-4 h-4 text-amber-500 mt-0.5 shrink-0" />
                  <div>
                    <span className="text-xs font-medium text-amber-700 dark:text-amber-400">Подсказка тренера:</span>
                    <p className="text-sm text-amber-800 dark:text-amber-300 mt-1">{hint}</p>
                  </div>
                </div>
              </div>
            )}

            <div className="flex gap-2">
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && sendMessage()}
                placeholder="Ваш ответ..."
                className="flex-1"
              />
              <Button onClick={sendMessage} disabled={!input.trim() || loading} size="sm">
                <Send className="w-4 h-4" />
              </Button>
              <Button onClick={getHint} disabled={hintLoading || loading} variant="ghost" size="sm" title="Подсказка">
                <Lightbulb className={`w-4 h-4 ${hintLoading ? 'animate-pulse' : ''}`} />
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
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
                {[
                  { label: 'Тактики', value: evaluation.tactic_score, color: 'text-blue-600 dark:text-blue-400' },
                  { label: 'Аргументы', value: evaluation.argument_score, color: 'text-emerald-600 dark:text-emerald-400' },
                  { label: 'Достижение целей', value: evaluation.goal_achievement, color: 'text-purple-600 dark:text-purple-400' },
                  { label: 'Общая оценка', value: evaluation.overall_score, color: 'text-zinc-900 dark:text-zinc-100' },
                ].map(({ label, value, color }) => (
                  <div key={label} className="text-center">
                    <div className={`text-3xl font-bold ${color}`}>{value}</div>
                    <div className="text-xs text-zinc-500 mt-1">{label}</div>
                    <div className="w-full bg-zinc-100 dark:bg-zinc-800 rounded-full h-1.5 mt-2">
                      <div
                        className={`h-1.5 rounded-full ${
                          value >= 7 ? 'bg-green-500' : value >= 4 ? 'bg-amber-500' : 'bg-red-500'
                        }`}
                        style={{ width: `${value * 10}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              <div className="space-y-4 text-sm">
                <div className="p-3 bg-green-50 dark:bg-green-900/10 rounded-lg">
                  <h4 className="font-medium text-green-700 dark:text-green-400 mb-1">Сильные стороны</h4>
                  <p className="text-green-800 dark:text-green-300">{evaluation.strengths}</p>
                </div>
                <div className="p-3 bg-amber-50 dark:bg-amber-900/10 rounded-lg">
                  <h4 className="font-medium text-amber-700 dark:text-amber-400 mb-1">Области роста</h4>
                  <p className="text-amber-800 dark:text-amber-300">{evaluation.improvements}</p>
                </div>
                <div className="p-3 bg-blue-50 dark:bg-blue-900/10 rounded-lg">
                  <h4 className="font-medium text-blue-700 dark:text-blue-400 mb-1">Рекомендации перед встречей</h4>
                  <p className="text-blue-800 dark:text-blue-300">{evaluation.recommendations}</p>
                </div>
              </div>
            </Card>
          )}
        </div>
      )}
    </div>
  )
}
