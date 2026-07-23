import { useRef, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Building2, Phone, FileText, Upload, Mic, Calendar, Target, Lightbulb, ChevronDown, ChevronRight } from 'lucide-react'
import { Card, PageHeader, Button, Badge } from '../components/ui'

interface Opponent {
  id: number
  name: string
  role: string
  company: string
  supplier_id: number | null
  contact_info: string | null
  notes: string | null
  created_at: string
}

interface Negotiation {
  id: number
  opponent_id: number
  opponent_name: string
  date: string
  topic: string
  our_goals: string | null
  outcome: string | null
  notes: string | null
  audio_file_path: string | null
}

interface AudioRecording {
  id: number
  negotiation_id: number
  file_path: string
  duration_sec: number | null
  format: string
  transcription_status: string
}

export default function OpponentDetail() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()

  const { data: opponent, isLoading } = useQuery<Opponent>({
    queryKey: ['opponent', id],
    queryFn: () => fetch(`/api/negotiations/opponents/${id}`).then((r) => r.json()),
    enabled: !!id,
  })

  const { data: negData } = useQuery<{ negotiations: Negotiation[] }>({
    queryKey: ['negotiations', id],
    queryFn: () => fetch(`/api/negotiations/negotiations?opponent_id=${id}`).then((r) => r.json()),
    enabled: !!id,
  })

  const negotiations = negData?.negotiations ?? []

  const uploadMutation = useMutation({
    mutationFn: async ({ negId, file }: { negId: number; file: File }) => {
      const formData = new FormData()
      formData.append('file', file)
      return fetch(`/api/negotiations/audio/upload?negotiation_id=${negId}`, {
        method: 'POST',
        body: formData,
      }).then((r) => r.json())
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['audioRecordings'] })
    },
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
      </div>
    )
  }

  if (!opponent || !opponent.id) {
    return (
      <div className="text-center py-12 text-zinc-500">
        Оппонент не найден
        <div className="mt-4">
          <Link to="/negotiations">
            <Button variant="ghost" size="sm">← Назад к списку</Button>
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div>
      <div className="mb-4">
        <Link to="/negotiations" className="inline-flex items-center gap-1 text-sm text-zinc-500 hover:text-zinc-800 dark:hover:text-zinc-200 transition-colors">
          <ArrowLeft className="w-4 h-4" />
          Назад к списку
        </Link>
      </div>

      <PageHeader
        title={opponent.name}
        description={opponent.role}
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <Card className="p-4">
          <h3 className="text-sm font-medium text-zinc-500 mb-3">Основная информация</h3>
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-sm">
              <Building2 className="w-4 h-4 text-zinc-400" />
              <span className="text-zinc-700 dark:text-zinc-300">{opponent.company}</span>
            </div>
            {opponent.contact_info && (
              <div className="flex items-center gap-2 text-sm">
                <Phone className="w-4 h-4 text-zinc-400" />
                <span className="text-zinc-700 dark:text-zinc-300">{opponent.contact_info}</span>
              </div>
            )}
          </div>
        </Card>

        <Card className="p-4">
          <h3 className="text-sm font-medium text-zinc-500 mb-3">Связанный поставщик</h3>
          <div className="text-sm text-zinc-700 dark:text-zinc-300">
            {opponent.supplier_id ? `Поставщик #${opponent.supplier_id}` : 'Не привязан'}
          </div>
        </Card>

        <Card className="p-4">
          <h3 className="text-sm font-medium text-zinc-500 mb-3">Заметки</h3>
          <div className="text-sm text-zinc-700 dark:text-zinc-300">
            {opponent.notes || 'Нет заметок'}
          </div>
        </Card>
      </div>

      <Card className="p-4">
        <h3 className="text-sm font-medium text-zinc-500 mb-4">
          <span className="inline-flex items-center gap-1.5">
            <FileText className="w-4 h-4" />
            Переговоры ({negotiations.length})
          </span>
        </h3>

        {negotiations.length === 0 ? (
          <p className="text-sm text-zinc-400 py-4">Переговоры не найдены</p>
        ) : (
          <div className="space-y-3">
            {negotiations.map((neg) => (
              <NegotiationRow
                key={neg.id}
                negotiation={neg}
                onUpload={(file) => uploadMutation.mutate({ negId: neg.id, file })}
              />
            ))}
          </div>
        )}
      </Card>

      <StrategySection opponentId={Number(id)} />
    </div>
  )
}

function NegotiationRow({ negotiation: neg, onUpload }: { negotiation: Negotiation; onUpload: (file: File) => void }) {
  const ref = useRef<HTMLInputElement>(null)

  return (
    <div className="border border-zinc-100 dark:border-zinc-800 rounded-lg p-4 hover:bg-zinc-50 dark:hover:bg-zinc-900/50 transition-colors">
      <div className="flex items-start justify-between mb-2">
        <div>
          <div className="font-medium text-zinc-800 dark:text-zinc-200">{neg.topic}</div>
          <div className="flex items-center gap-3 mt-1 text-xs text-zinc-500">
            <span className="inline-flex items-center gap-1">
              <Calendar className="w-3 h-3" />
              {neg.date}
            </span>
            <Badge variant={neg.outcome ? 'success' : 'neutral'} className="text-xs">
              {neg.outcome ? 'Завершён' : 'В процессе'}
            </Badge>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <input
            ref={ref}
            type="file"
            accept="audio/*"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0]
              if (file) onUpload(file)
              e.target.value = ''
            }}
          />
          <Button variant="ghost" size="sm" onClick={() => ref.current?.click()}>
            <Upload className="w-3.5 h-3.5" />
          </Button>
        </div>
      </div>
      {neg.our_goals && (
        <div className="text-sm text-zinc-600 dark:text-zinc-400 mt-2">
          <span className="inline-flex items-center gap-1 text-xs font-medium text-zinc-500 mb-1">
            <Target className="w-3 h-3" />
            Наши цели:
          </span>
          <p className="ml-4">{neg.our_goals}</p>
        </div>
      )}
      {neg.notes && (
        <div className="text-sm text-zinc-600 dark:text-zinc-400 mt-2">
          <span className="text-xs font-medium text-zinc-500">Заметки:</span>
          <p className="ml-4">{neg.notes}</p>
        </div>
      )}
      <AudioRecordings negotiationId={neg.id} />
    </div>
  )
}

function AudioRecordings({ negotiationId }: { negotiationId: number }) {
  const { data } = useQuery<{ recordings: AudioRecording[] }>({
    queryKey: ['audioRecordings', negotiationId],
    queryFn: () => fetch(`/api/negotiations/audio/${negotiationId}`).then((r) => r.json()),
  })

  const recordings = data?.recordings ?? []

  if (recordings.length === 0) return null

  return (
    <div className="mt-3 pt-3 border-t border-zinc-100 dark:border-zinc-800">
      <div className="text-xs font-medium text-zinc-500 mb-2">
        <span className="inline-flex items-center gap-1">
          <Mic className="w-3 h-3" />
          Аудиозаписи
        </span>
      </div>
      <div className="space-y-1">
        {recordings.map((rec) => (
          <div key={rec.id} className="flex items-center gap-2 text-xs text-zinc-600 dark:text-zinc-400">
            <Badge variant={rec.transcription_status === 'completed' ? 'success' : rec.transcription_status === 'pending' ? 'warning' : 'neutral'} className="text-[10px]">
              {rec.transcription_status}
            </Badge>
            <span>{rec.format.toUpperCase()}</span>
            {rec.duration_sec && <span>{rec.duration_sec}с</span>}
          </div>
        ))}
      </div>
    </div>
  )
}

interface Strategy {
  recommended_approach: string
  dos_and_donts: Record<string, string[]>
  opening_lines: string
  concessions_strategy: string
  key_arguments: string[]
  topics_to_avoid: string[]
}

function StrategySection({ opponentId }: { opponentId: number }) {
  const [expanded, setExpanded] = useState(false)
  const [strategy, setStrategy] = useState<Strategy | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const generate = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(`/api/negotiations/opponents/${opponentId}/strategy`)
      const data = await res.json()
      if (data.error) {
        setError(data.error)
      } else {
        setStrategy(data.strategy)
        setExpanded(true)
      }
    } catch {
      setError('Ошибка при генерации стратегии')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card className="p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-medium text-zinc-500">
          <span className="inline-flex items-center gap-1.5">
            <Lightbulb className="w-4 h-4" />
            Стратегия переговоров
          </span>
        </h3>
        <div className="flex items-center gap-2">
          {strategy && (
            <button
              onClick={() => setExpanded(!expanded)}
              className="text-zinc-400 hover:text-zinc-600 transition-colors"
            >
              {expanded ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
            </button>
          )}
          <Button variant="ghost" size="sm" onClick={generate} disabled={loading}>
            {loading ? (
              <span className="inline-flex items-center gap-1">
                <span className="w-3 h-3 border border-zinc-300 border-t-zinc-600 rounded-full animate-spin" />
                Генерация...
              </span>
            ) : (
              <span className="inline-flex items-center gap-1">
                <Lightbulb className="w-3.5 h-3.5" />
                {strategy ? 'Обновить' : 'Сгенерировать'}
              </span>
            )}
          </Button>
        </div>
      </div>

      {error && (
        <p className="text-sm text-red-500 mb-3">{error}</p>
      )}

      {strategy && expanded && (
        <div className="space-y-4 text-sm">
          <StrategyBlock title="Рекомендуемый подход" content={strategy.recommended_approach} />
          {Object.keys(strategy.dos_and_donts).length > 0 && (
            <div>
              <h4 className="font-medium text-zinc-700 dark:text-zinc-300 mb-1">Рекомендации</h4>
              {Object.entries(strategy.dos_and_donts).map(([key, values]) => (
                <div key={key} className="ml-2 mb-1">
                  <span className="font-medium text-zinc-600 dark:text-zinc-400">{key}:</span>
                  {Array.isArray(values) ? (
                    <ul className="list-disc list-inside ml-2 text-zinc-600 dark:text-zinc-400">
                      {values.map((v, i) => <li key={i}>{v}</li>)}
                    </ul>
                  ) : (
                    <span className="ml-2 text-zinc-600 dark:text-zinc-400">{String(values)}</span>
                  )}
                </div>
              ))}
            </div>
          )}
          <StrategyBlock title="Вступительные фразы" content={strategy.opening_lines} />
          <StrategyBlock title="Стратегия уступок" content={strategy.concessions_strategy} />
          {strategy.key_arguments?.length > 0 && (
            <div>
              <h4 className="font-medium text-zinc-700 dark:text-zinc-300 mb-1">Ключевые аргументы</h4>
              <ul className="list-disc list-inside ml-2 text-zinc-600 dark:text-zinc-400">
                {strategy.key_arguments.map((arg, i) => <li key={i}>{arg}</li>)}
              </ul>
            </div>
          )}
          {strategy.topics_to_avoid?.length > 0 && (
            <div>
              <h4 className="font-medium text-zinc-700 dark:text-zinc-300 mb-1">Темы-триггеры (избегать)</h4>
              <ul className="list-disc list-inside ml-2 text-zinc-600 dark:text-zinc-400">
                {strategy.topics_to_avoid.map((topic, i) => <li key={i}>{topic}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}

      {strategy && !expanded && (
        <p className="text-xs text-zinc-400">Стратегия сгенерирована. Нажмите для просмотра.</p>
      )}

      {!strategy && !error && !loading && (
        <p className="text-xs text-zinc-400">
          Сгенерируйте стратегию на основе профиля оппонента. Сначала необходимо провести анализ.
        </p>
      )}
    </Card>
  )
}

function StrategyBlock({ title, content }: { title: string; content: string | undefined }) {
  if (!content) return null
  return (
    <div>
      <h4 className="font-medium text-zinc-700 dark:text-zinc-300 mb-1">{title}</h4>
      <p className="text-zinc-600 dark:text-zinc-400 whitespace-pre-line">{content}</p>
    </div>
  )
}
