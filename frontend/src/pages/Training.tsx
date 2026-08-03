import { useState, useRef, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Send, Play, BarChart3, Bot, User, Lightbulb, RotateCcw, History, Volume2, Loader2 } from 'lucide-react'
import { Card, PageHeader, Button, Input } from '../components/ui'
import { useTrainingSession } from '../hooks/useTrainingSession'
import { useTTS } from '../hooks/useTTS'
import { useToast } from '../components/Toast'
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

interface Opponent {
  id: number
  name: string
  company: string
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
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const session = useTrainingSession()
  const tts = useTTS()
  const { addToast } = useToast()

  const handleEvaluate = async () => {
    const badges = await session.evaluate()
    if (badges && badges.length > 0) {
      for (const badge of badges) {
        addToast({
          title: `Достижение: ${badge.name}`,
          description: badge.description,
          icon: BADGE_ICONS[badge.achievement_type],
        })
      }
    }
  }

  const { data: opponentsData } = useQuery<{ opponents: Opponent[] }>({
    queryKey: ['opponents'],
    queryFn: () => fetch('/api/negotiations/opponents').then((r) => r.json()),
  })

  const opponents = opponentsData?.opponents ?? []

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [session.messages])

  useEffect(() => {
    if (!tts.autoPlay || session.messages.length === 0) return
    const last = session.messages[session.messages.length - 1]
    if (last.role === 'assistant' && tts.speakingIdx === null) {
      tts.speak(last.content, session.messages.length - 1)
    }
  }, [session.messages, tts.autoPlay])

  const handleStart = () => {
    if (!opponentId || !scenario.trim()) return
    session.startSession(opponentId, scenario)
  }

  const handleSend = () => {
    if (!input.trim()) return
    session.sendMessage(input.trim())
    setInput('')
  }

  const handleReset = () => {
    session.reset()
    setScenario('')
  }

  return (
    <div className="p-6 sm:p-8">
      <PageHeader
        title="Тренировка переговоров"
        description="Виртуальный оппонент для практики"
        action={
          <div className="flex items-center gap-3">
            <Link to="/training/history" className="inline-flex items-center gap-1.5 text-sm text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-100">
              <History className="w-4 h-4" />
              История
            </Link>
          </div>
        }
      />

      {!session.sessionId ? (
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
                    onClick={() => tts.setVoice(v)}
                    className={`px-3 py-1.5 text-xs font-medium rounded-lg border transition-colors ${
                      tts.voice === v
                        ? 'bg-blue-100 dark:bg-blue-900/30 border-blue-300 dark:border-blue-700 text-blue-700 dark:text-blue-400'
                        : 'border-zinc-200 dark:border-zinc-700 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-50 dark:hover:bg-zinc-800'
                    }`}
                  >
                    {v === 'male' ? 'Дмитрий (м)' : 'Светлана (ж)'}
                  </button>
                ))}
              </div>
            </div>

            <Button onClick={handleStart} disabled={!opponentId || !scenario.trim() || session.loading}>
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
                  checked={tts.autoPlay}
                  onChange={(e) => tts.setAutoPlay(e.target.checked)}
                  className="rounded border-zinc-300 dark:border-zinc-600"
                />
                <Volume2 className="w-3 h-3" />
                Автоозвучка
              </label>
              <Button variant="ghost" size="sm" onClick={handleReset}>
                <RotateCcw className="w-3.5 h-3.5 mr-1" />
                Новая сессия
              </Button>
            </div>
          </div>

          {session.error && (
            <div className="flex items-center gap-2 p-3 bg-red-50 dark:bg-red-950/20 border border-red-200 dark:border-red-900/40 rounded-lg text-sm text-red-700 dark:text-red-400">
              <span className="flex-1">{session.error}</span>
              <button onClick={session.clearError} className="text-xs underline shrink-0">Закрыть</button>
            </div>
          )}

          <Card className="p-4">
            <div className="space-y-3 max-h-[500px] overflow-y-auto mb-4">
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
                    {msg.role === 'assistant' && (
                      <button
                        onClick={() => tts.speak(msg.content, i)}
                        disabled={tts.speakingIdx !== null}
                        className="ml-2 inline-flex items-center opacity-50 hover:opacity-100 transition"
                        title="Озвучить"
                      >
                        {tts.speakingIdx === i ? (
                          <Loader2 className="w-3 h-3 animate-spin" />
                        ) : (
                          <Volume2 className="w-3 h-3" />
                        )}
                      </button>
                    )}
                  </div>
                </div>
              ))}
              {session.loading && (
                <div className="flex justify-start">
                  <div className="bg-zinc-100 dark:bg-zinc-800 rounded-lg px-3 py-2 text-sm text-zinc-400">
                    Думаю...
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {session.hint && (
              <div className="mb-3 p-3 bg-amber-50 dark:bg-amber-900/10 border border-amber-200 dark:border-amber-800 rounded-lg">
                <div className="flex items-start gap-2">
                  <Lightbulb className="w-4 h-4 text-amber-500 mt-0.5 shrink-0" />
                  <div>
                    <span className="text-xs font-medium text-amber-700 dark:text-amber-400">Подсказка тренера:</span>
                    <p className="text-sm text-amber-800 dark:text-amber-300 mt-1">{session.hint}</p>
                  </div>
                </div>
              </div>
            )}

            <div className="flex gap-2">
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleSend()}
                placeholder="Ваш ответ..."
                className="flex-1"
              />
              <Button onClick={handleSend} disabled={!input.trim() || session.loading} size="sm">
                <Send className="w-4 h-4" />
              </Button>
              <Button onClick={() => opponentId && session.getHint(opponentId)} disabled={session.hintLoading || session.loading} variant="ghost" size="sm" title="Подсказка">
                <Lightbulb className={`w-4 h-4 ${session.hintLoading ? 'animate-pulse' : ''}`} />
              </Button>
              <Button onClick={handleEvaluate} disabled={session.loading || session.messages.length < 2} variant="ghost" size="sm">
                <BarChart3 className="w-4 h-4 mr-1" />
                Оценить
              </Button>
            </div>
          </Card>

          {session.evaluation && (
            <Card className="p-6">
              <h3 className="text-lg font-semibold text-zinc-900 dark:text-zinc-100 mb-4">
                Результаты тренировки
              </h3>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
                {[
                  { label: 'Тактики', value: session.evaluation.tactic_score, color: 'text-blue-600 dark:text-blue-400' },
                  { label: 'Аргументы', value: session.evaluation.argument_score, color: 'text-emerald-600 dark:text-emerald-400' },
                  { label: 'Достижение целей', value: session.evaluation.goal_achievement, color: 'text-purple-600 dark:text-purple-400' },
                  { label: 'Общая оценка', value: session.evaluation.overall_score, color: 'text-zinc-900 dark:text-zinc-100' },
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
                  <p className="text-green-800 dark:text-green-300">{session.evaluation.strengths}</p>
                </div>
                <div className="p-3 bg-amber-50 dark:bg-amber-900/10 rounded-lg">
                  <h4 className="font-medium text-amber-700 dark:text-amber-400 mb-1">Области роста</h4>
                  <p className="text-amber-800 dark:text-amber-300">{session.evaluation.improvements}</p>
                </div>
                <div className="p-3 bg-blue-50 dark:bg-blue-900/10 rounded-lg">
                  <h4 className="font-medium text-blue-700 dark:text-blue-400 mb-1">Рекомендации перед встречей</h4>
                  <p className="text-blue-800 dark:text-blue-300">{session.evaluation.recommendations}</p>
                </div>
              </div>
            </Card>
          )}
        </div>
      )}
    </div>
  )
}
