import { useRef, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Building2, Phone, FileText, Upload, Mic, Calendar, Target, Lightbulb, ChevronDown, ChevronRight, Shield, AlertTriangle, CheckCircle, MessageSquare, UserCheck, ShoppingCart, GitCompare, Sparkles } from 'lucide-react'
import { Card, PageHeader, Button, Badge, Tabs } from '../components/ui'

interface Opponent {
  id: number
  name: string
  role: string
  company: string
  supplier_id: number | null
  supplier_name: string | null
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

interface OpponentProfile {
  negotiation_style: string
  pressure_tactics: string[]
  weaknesses: string[]
  strengths: string[]
  communication_patterns: string
  risk_tolerance: string
  trigger_topics?: string[]
  concession_patterns?: string
  created_at: string
}

interface Transcript {
  id: number
  recording_id: number
  text: string
  language: string
  word_count: number
  created_at: string
  format: string
  duration_sec: number | null
}

interface TranscriptSegment {
  id: number
  transcript_id: number
  speaker: string
  text: string
  start_time: number
  end_time: number
  sentiment: number | null
}

const STYLE_COLORS: Record<string, string> = {
  aggressive: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
  passive: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
  collaborative: 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
  mixed: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
}

const STYLE_LABELS: Record<string, string> = {
  aggressive: 'Агрессивный',
  passive: 'Пассивный',
  collaborative: 'Коллаборативный',
  mixed: 'Смешанный',
}

export default function OpponentDetail() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()
  const [activeTab, setActiveTab] = useState('info')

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

  const { data: profileData } = useQuery<{ profile: OpponentProfile | null }>({
    queryKey: ['opponentProfile', id],
    queryFn: () => fetch(`/api/negotiations/opponents/${id}/profile`).then((r) => r.json()),
    enabled: !!id,
  })

  const negotiations = negData?.negotiations ?? []
  const profile = profileData?.profile ?? null

  const analyzeMutation = useMutation({
    mutationFn: () =>
      fetch(`/api/negotiations/opponents/${id}/analyze`, { method: 'POST' }).then((r) => r.json()),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['opponentProfile', id] })
    },
  })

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

  const tabs = [
    { key: 'info', label: 'Информация', icon: <FileText className="w-4 h-4" /> },
    { key: 'profile', label: 'Профиль', icon: <Shield className="w-4 h-4" /> },
    { key: 'transcripts', label: 'Стенограммы', icon: <MessageSquare className="w-4 h-4" /> },
    { key: 'strategy', label: 'Стратегия', icon: <Lightbulb className="w-4 h-4" /> },
    { key: 'deals', label: 'Сделки', icon: <ShoppingCart className="w-4 h-4" /> },
    { key: 'compare', label: 'Сравнение', icon: <GitCompare className="w-4 h-4" /> },
    { key: 'recommendations', label: 'AI-рекомендации', icon: <Sparkles className="w-4 h-4" /> },
  ]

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

      {profile && (
        <div className="mb-6 flex items-center gap-2">
          <span className="text-sm text-zinc-500">Стиль:</span>
          <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium ${STYLE_COLORS[profile.negotiation_style] ?? STYLE_COLORS.mixed}`}>
            <Shield className="w-3 h-3" />
            {STYLE_LABELS[profile.negotiation_style] ?? profile.negotiation_style}
          </span>
        </div>
      )}

      <Tabs tabs={tabs} active={activeTab} onChange={setActiveTab} className="mb-6" />

      {activeTab === 'info' && (
        <InfoTab opponent={opponent} negotiations={negotiations} onUpload={(negId, file) => uploadMutation.mutate({ negId, file })} />
      )}

      {activeTab === 'profile' && (
        <ProfileTab
          profile={profile}
          onAnalyze={() => analyzeMutation.mutate()}
          isAnalyzing={analyzeMutation.isPending}
        />
      )}

      {activeTab === 'transcripts' && (
        <TranscriptsTab negotiations={negotiations} />
      )}

      {activeTab === 'strategy' && (
        <StrategyTab opponentId={Number(id)} profile={profile} />
      )}

      {activeTab === 'deals' && (
        <DealsTab opponentId={Number(id)} />
      )}

      {activeTab === 'compare' && (
        <CompareTab currentOpponentId={Number(id)} />
      )}

      {activeTab === 'recommendations' && (
        <RecommendationsTab opponentId={Number(id)} />
      )}
    </div>
  )
}

function InfoTab({ opponent, negotiations, onUpload }: { opponent: Opponent; negotiations: Negotiation[]; onUpload: (negId: number, file: File) => void }) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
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
            {opponent.supplier_name ?? (opponent.supplier_id ? `Поставщик #${opponent.supplier_id}` : 'Не привязан')}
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
              <NegotiationRow key={neg.id} negotiation={neg} onUpload={(file) => onUpload(neg.id, file)} />
            ))}
          </div>
        )}
      </Card>
    </div>
  )
}

function ProfileTab({ profile, onAnalyze, isAnalyzing }: { profile: OpponentProfile | null; onAnalyze: () => void; isAnalyzing: boolean }) {
  if (!profile) {
    return (
      <Card className="p-6 text-center">
        <Shield className="w-12 h-12 text-zinc-300 dark:text-zinc-600 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-zinc-700 dark:text-zinc-300 mb-2">Профиль не сформирован</h3>
        <p className="text-sm text-zinc-500 mb-4">
          Загрузите аудиозаписи встреч и запустите анализ для автоматического построения поведенческого профиля.
        </p>
        <Button onClick={onAnalyze} disabled={isAnalyzing}>
          {isAnalyzing ? (
            <span className="inline-flex items-center gap-2">
              <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              Анализ...
            </span>
          ) : (
            <span className="inline-flex items-center gap-2">
              <UserCheck className="w-4 h-4" />
              Сформировать профиль
            </span>
          )}
        </Button>
      </Card>
    )
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="p-5">
          <h3 className="text-sm font-medium text-zinc-500 mb-4 flex items-center gap-2">
            <Shield className="w-4 h-4" />
            Стиль ведения
          </h3>
          <div className={`inline-flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium ${STYLE_COLORS[profile.negotiation_style] ?? STYLE_COLORS.mixed}`}>
            {STYLE_LABELS[profile.negotiation_style] ?? profile.negotiation_style}
          </div>
          {profile.communication_patterns && (
            <p className="mt-3 text-sm text-zinc-600 dark:text-zinc-400">{profile.communication_patterns}</p>
          )}
        </Card>

        <Card className="p-5">
          <h3 className="text-sm font-medium text-zinc-500 mb-4 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" />
            Толерантность к рискам
          </h3>
          <div className="flex gap-2">
            {['low', 'medium', 'high'].map((level) => (
              <span
                key={level}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium ${
                  profile.risk_tolerance === level
                    ? level === 'low' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400'
                      : level === 'medium' ? 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400'
                      : 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'
                    : 'bg-zinc-100 text-zinc-400 dark:bg-zinc-800 dark:text-zinc-600'
                }`}
              >
                {level === 'low' ? 'Низкий' : level === 'medium' ? 'Средний' : 'Высокий'}
              </span>
            ))}
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="p-5">
          <h3 className="text-sm font-medium text-zinc-500 mb-4 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-500" />
            Тактики давления ({profile.pressure_tactics.length})
          </h3>
          {profile.pressure_tactics.length === 0 ? (
            <p className="text-sm text-zinc-400">Не выявлены</p>
          ) : (
            <div className="flex flex-wrap gap-2">
              {profile.pressure_tactics.map((tactic) => (
                <span key={tactic} className="px-2 py-1 bg-amber-50 dark:bg-amber-900/20 text-amber-700 dark:text-amber-400 rounded text-xs font-medium">
                  {tactic}
                </span>
              ))}
            </div>
          )}
        </Card>

        <Card className="p-5">
          <h3 className="text-sm font-medium text-zinc-500 mb-4 flex items-center gap-2">
            <CheckCircle className="w-4 h-4 text-green-500" />
            Сильные стороны ({profile.strengths.length})
          </h3>
          {profile.strengths.length === 0 ? (
            <p className="text-sm text-zinc-400">Не выявлены</p>
          ) : (
            <ul className="space-y-1.5">
              {profile.strengths.map((s, i) => (
                <li key={i} className="text-sm text-zinc-700 dark:text-zinc-300 flex items-start gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-green-500 mt-1.5 shrink-0" />
                  {s}
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <Card className="p-5">
        <h3 className="text-sm font-medium text-zinc-500 mb-4 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-red-500" />
          Слабые стороны ({profile.weaknesses.length})
        </h3>
        {profile.weaknesses.length === 0 ? (
          <p className="text-sm text-zinc-400">Не выявлены</p>
        ) : (
          <ul className="space-y-1.5">
            {profile.weaknesses.map((w, i) => (
              <li key={i} className="text-sm text-zinc-700 dark:text-zinc-300 flex items-start gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-red-500 mt-1.5 shrink-0" />
                {w}
              </li>
            ))}
          </ul>
        )}
      </Card>

      {profile.concession_patterns && (
        <Card className="p-5">
          <h3 className="text-sm font-medium text-zinc-500 mb-3">Паттерны уступок</h3>
          <p className="text-sm text-zinc-600 dark:text-zinc-400 whitespace-pre-line">{profile.concession_patterns}</p>
        </Card>
      )}
    </div>
  )
}

function TranscriptsTab({ negotiations }: { negotiations: Negotiation[] }) {
  const [selectedNegId, setSelectedNegId] = useState<number | null>(null)

  return (
    <div className="space-y-6">
      <Card className="p-4">
        <label className="block text-sm font-medium text-zinc-700 dark:text-zinc-300 mb-2">
          Выберите встречу для просмотра стенограммы
        </label>
        <select
          value={selectedNegId ?? ''}
          onChange={(e) => setSelectedNegId(Number(e.target.value) || null)}
          className="w-full px-3 py-2 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900"
        >
          <option value="">Все встречи</option>
          {negotiations.map((neg) => (
            <option key={neg.id} value={neg.id}>
              {neg.date} — {neg.topic}
            </option>
          ))}
        </select>
      </Card>

      {selectedNegId ? (
        <TranscriptViewer negotiationId={selectedNegId} />
      ) : (
        <Card className="p-6 text-center">
          <MessageSquare className="w-12 h-12 text-zinc-300 dark:text-zinc-600 mx-auto mb-4" />
          <p className="text-sm text-zinc-500">Выберите встречу для просмотра стенограммы</p>
        </Card>
      )}
    </div>
  )
}

function TranscriptViewer({ negotiationId }: { negotiationId: number }) {
  const { data: transcriptsData } = useQuery<{ transcripts: Transcript[] }>({
    queryKey: ['transcripts', negotiationId],
    queryFn: () => fetch(`/api/negotiations/negotiations/${negotiationId}/transcripts`).then((r) => r.json()),
    enabled: !!negotiationId,
  })

  const transcripts = transcriptsData?.transcripts ?? []

  if (transcripts.length === 0) {
    return (
      <Card className="p-6 text-center">
        <Mic className="w-12 h-12 text-zinc-300 dark:text-zinc-600 mx-auto mb-4" />
        <p className="text-sm text-zinc-500">Стенограммы не найдены. Загрузите аудио и запустите расшифровку.</p>
      </Card>
    )
  }

  return (
    <div className="space-y-4">
      {transcripts.map((t) => (
        <TranscriptDetail key={t.id} transcript={t} />
      ))}
    </div>
  )
}

function TranscriptDetail({ transcript }: { transcript: Transcript }) {
  const [expanded, setExpanded] = useState(false)

  const { data: segmentsData } = useQuery<{ segments: TranscriptSegment[] }>({
    queryKey: ['segments', transcript.id],
    queryFn: () => fetch(`/api/negotiations/transcripts/${transcript.id}/segments`).then((r) => r.json()),
    enabled: expanded,
  })

  const segments = segmentsData?.segments ?? []

  return (
    <Card className="p-4">
      <div
        className="flex items-center justify-between cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-center gap-3">
          <Mic className="w-4 h-4 text-zinc-400" />
          <div>
            <span className="text-sm font-medium text-zinc-700 dark:text-zinc-300">
              Стенограмма #{transcript.id}
            </span>
            <span className="text-xs text-zinc-500 ml-2">
              {transcript.word_count} слов · {transcript.language}
            </span>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="success" className="text-xs">Расшифровано</Badge>
          {expanded ? <ChevronDown className="w-4 h-4 text-zinc-400" /> : <ChevronRight className="w-4 h-4 text-zinc-400" />}
        </div>
      </div>

      {expanded && (
        <div className="mt-4 space-y-2 max-h-[500px] overflow-y-auto">
          {segments.length === 0 ? (
            <p className="text-sm text-zinc-400">Сегменты не найдены</p>
          ) : (
            segments.map((seg) => (
              <div
                key={seg.id}
                className={`flex gap-3 p-3 rounded-lg ${
                  seg.speaker === 'us'
                    ? 'bg-blue-50 dark:bg-blue-900/10'
                    : 'bg-zinc-50 dark:bg-zinc-900/50'
                }`}
              >
                <div className="shrink-0">
                  <span className={`inline-flex items-center justify-center w-6 h-6 rounded-full text-xs font-medium ${
                    seg.speaker === 'us'
                      ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400'
                      : 'bg-zinc-200 text-zinc-700 dark:bg-zinc-700 dark:text-zinc-300'
                  }`}>
                    {seg.speaker === 'us' ? 'М' : 'О'}
                  </span>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-xs text-zinc-400">
                      {Math.floor(seg.start_time / 60)}:{String(Math.floor(seg.start_time % 60)).padStart(2, '0')}
                    </span>
                    {seg.sentiment !== null && seg.sentiment !== undefined && (
                      <span className={`text-xs px-1.5 py-0.5 rounded ${
                        seg.sentiment > 0.3 ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400'
                        : seg.sentiment < -0.3 ? 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'
                        : 'bg-zinc-100 text-zinc-500 dark:bg-zinc-800 dark:text-zinc-400'
                      }`}>
                        {seg.sentiment > 0.3 ? '+' : ''}{(seg.sentiment * 100).toFixed(0)}%
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-zinc-700 dark:text-zinc-300">{seg.text}</p>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </Card>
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
  const queryClient = useQueryClient()

  const { data } = useQuery<{ recordings: AudioRecording[] }>({
    queryKey: ['audioRecordings', negotiationId],
    queryFn: () => fetch(`/api/negotiations/audio/${negotiationId}`).then((r) => r.json()),
  })

  const recordings = data?.recordings ?? []

  const transcribeMutation = useMutation({
    mutationFn: (recordingId: number) =>
      fetch(`/api/negotiations/audio/${recordingId}/transcribe`, { method: 'POST' }).then((r) => r.json()),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['audioRecordings', negotiationId] })
      queryClient.invalidateQueries({ queryKey: ['transcripts', negotiationId] })
    },
  })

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
            {rec.transcription_status === 'pending' && (
              <Button
                variant="ghost"
                size="sm"
                className="h-5 text-[10px]"
                onClick={() => transcribeMutation.mutate(rec.id)}
                disabled={transcribeMutation.isPending}
              >
                {transcribeMutation.isPending ? 'Расшифровка...' : 'Расшифровать'}
              </Button>
            )}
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

function StrategyTab({ opponentId, profile }: { opponentId: number; profile: OpponentProfile | null }) {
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
      }
    } catch {
      setError('Ошибка при генерации стратегии')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {!profile && (
        <Card className="p-4 bg-amber-50 dark:bg-amber-900/10 border-amber-200 dark:border-amber-800">
          <p className="text-sm text-amber-700 dark:text-amber-400">
            Сначала сформируйте профиль оппонента на вкладке "Профиль" для более точных рекомендаций.
          </p>
        </Card>
      )}

      <Card className="p-5">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium text-zinc-500 flex items-center gap-2">
            <Lightbulb className="w-4 h-4" />
            Стратегия переговоров
          </h3>
          <Button onClick={generate} disabled={loading} size="sm">
            {loading ? (
              <span className="inline-flex items-center gap-2">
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

        {error && <p className="text-sm text-red-500 mb-3">{error}</p>}

        {strategy && (
          <div className="space-y-5 text-sm">
            <StrategyBlock title="Рекомендуемый подход" content={strategy.recommended_approach} />

            {Object.keys(strategy.dos_and_donts).length > 0 && (
              <div>
                <h4 className="font-medium text-zinc-700 dark:text-zinc-300 mb-2">Рекомендации</h4>
                {Object.entries(strategy.dos_and_donts).map(([key, values]) => (
                  <div key={key} className="ml-2 mb-2">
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
                <h4 className="font-medium text-zinc-700 dark:text-zinc-300 mb-2">Ключевые аргументы</h4>
                <ul className="space-y-1 ml-2 text-zinc-600 dark:text-zinc-400">
                  {strategy.key_arguments.map((arg, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-1.5 shrink-0" />
                      {arg}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {strategy.topics_to_avoid?.length > 0 && (
              <div>
                <h4 className="font-medium text-zinc-700 dark:text-zinc-300 mb-2">Темы-триггеры (избегать)</h4>
                <ul className="space-y-1 ml-2 text-zinc-600 dark:text-zinc-400">
                  {strategy.topics_to_avoid.map((topic, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <AlertTriangle className="w-3 h-3 text-amber-500 mt-0.5 shrink-0" />
                      {topic}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {!strategy && !error && !loading && (
          <p className="text-xs text-zinc-400 py-4 text-center">
            Нажмите "Сгенерировать" для получения стратегии на основе профиля оппонента.
          </p>
        )}
      </Card>
    </div>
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

function DealsTab({ opponentId }: { opponentId: number }) {
  const { data, isLoading } = useQuery<{ deals: { date: string; material: string; volume_tons: number; price_per_ton: number; total_cost: number; contract_number: string | null }[] }>({
    queryKey: ['dealHistory', opponentId],
    queryFn: () => fetch(`/api/negotiations/opponents/${opponentId}/deal-history`).then((r) => r.json()),
    enabled: !!opponentId,
  })

  const deals = data?.deals ?? []

  if (isLoading) {
    return <div className="py-8 text-center text-sm text-zinc-400">Загрузка...</div>
  }

  if (deals.length === 0) {
    return (
      <Card className="p-8 text-center">
        <ShoppingCart className="w-8 h-8 text-zinc-300 mx-auto mb-2" />
        <p className="text-sm text-zinc-500">Нет данных о сделках</p>
      </Card>
    )
  }

  return (
    <Card>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-zinc-100 dark:border-zinc-800">
              <th className="text-left py-2 px-3 text-xs font-medium text-zinc-500">Дата</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-zinc-500">Материал</th>
              <th className="text-right py-2 px-3 text-xs font-medium text-zinc-500">Объём, т</th>
              <th className="text-right py-2 px-3 text-xs font-medium text-zinc-500">Цена, ₽/т</th>
              <th className="text-right py-2 px-3 text-xs font-medium text-zinc-500">Сумма</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-zinc-500">Контракт</th>
            </tr>
          </thead>
          <tbody>
            {deals.map((d, i) => (
              <tr key={i} className="border-b border-zinc-50 dark:border-zinc-800/50 last:border-0">
                <td className="py-2 px-3">{new Date(d.date).toLocaleDateString('ru-RU')}</td>
                <td className="py-2 px-3 font-medium">{d.material}</td>
                <td className="py-2 px-3 text-right">{d.volume_tons?.toLocaleString('ru-RU')}</td>
                <td className="py-2 px-3 text-right">{d.price_per_ton?.toLocaleString('ru-RU')}</td>
                <td className="py-2 px-3 text-right font-medium">{d.total_cost?.toLocaleString('ru-RU')} ₽</td>
                <td className="py-2 px-3 text-zinc-500">{d.contract_number ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  )
}

function CompareTab({ currentOpponentId }: { currentOpponentId: number }) {
  const [selectedIds, setSelectedIds] = useState<number[]>([currentOpponentId])

  const { data: opponentsData } = useQuery<{ opponents: { id: number; name: string; company: string }[] }>({
    queryKey: ['opponents'],
    queryFn: () => fetch('/api/negotiations/opponents').then((r) => r.json()),
  })

  const idsParam = selectedIds.join(',')
  const { data, isLoading } = useQuery<{ comparison: { opponent_id: number; name: string; company: string; style: string | null; tactics: string[]; weaknesses: string[]; strengths: string[]; sessions: number; avg_score: number }[] }>({
    queryKey: ['compare', idsParam],
    queryFn: () => fetch(`/api/negotiations/opponents/compare?opponent_ids=${idsParam}`).then((r) => r.json()),
    enabled: selectedIds.length >= 2,
  })

  const opponents = opponentsData?.opponents ?? []
  const comparison = data?.comparison ?? []

  const toggleId = (id: number) => {
    setSelectedIds((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id])
  }

  return (
    <div className="space-y-4">
      <Card className="p-4">
        <h3 className="text-sm font-medium text-zinc-500 mb-2">Выберите оппонентов для сравнения</h3>
        <div className="flex flex-wrap gap-2">
          {opponents.map((o) => (
            <label
              key={o.id}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-sm cursor-pointer transition ${
                selectedIds.includes(o.id)
                  ? 'bg-blue-50 dark:bg-blue-900/20 border-blue-300 dark:border-blue-700 text-blue-700 dark:text-blue-400'
                  : 'border-zinc-200 dark:border-zinc-700 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-50 dark:hover:bg-zinc-800'
              }`}
            >
              <input
                type="checkbox"
                checked={selectedIds.includes(o.id)}
                onChange={() => toggleId(o.id)}
                className="sr-only"
              />
              {o.name}
            </label>
          ))}
        </div>
      </Card>

      {selectedIds.length < 2 && (
        <p className="text-sm text-zinc-400 text-center py-4">Выберите минимум 2 оппонентов</p>
      )}

      {isLoading && <div className="py-8 text-center text-sm text-zinc-400">Загрузка...</div>}

      {comparison.length >= 2 && (
        <Card>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-zinc-100 dark:border-zinc-800">
                  <th className="text-left py-2 px-3 text-xs font-medium text-zinc-500">Параметр</th>
                  {comparison.map((c) => (
                    <th key={c.opponent_id} className="text-left py-2 px-3 text-xs font-medium text-zinc-500">{c.name}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr className="border-b border-zinc-50 dark:border-zinc-800/50">
                  <td className="py-2 px-3 text-zinc-500">Компания</td>
                  {comparison.map((c) => <td key={c.opponent_id} className="py-2 px-3">{c.company}</td>)}
                </tr>
                <tr className="border-b border-zinc-50 dark:border-zinc-800/50">
                  <td className="py-2 px-3 text-zinc-500">Стиль</td>
                  {comparison.map((c) => (
                    <td key={c.opponent_id} className="py-2 px-3">
                      {c.style && (
                        <span className={`inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-medium ${
                          c.style === 'aggressive' ? 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'
                          : c.style === 'passive' ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400'
                          : c.style === 'collaborative' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400'
                          : 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400'
                        }`}>{c.style}</span>
                      )}
                    </td>
                  ))}
                </tr>
                <tr className="border-b border-zinc-50 dark:border-zinc-800/50">
                  <td className="py-2 px-3 text-zinc-500">Тренировок</td>
                  {comparison.map((c) => <td key={c.opponent_id} className="py-2 px-3">{c.sessions}</td>)}
                </tr>
                <tr className="border-b border-zinc-50 dark:border-zinc-800/50">
                  <td className="py-2 px-3 text-zinc-500">Средний балл</td>
                  {comparison.map((c) => (
                    <td key={c.opponent_id} className={`py-2 px-3 font-semibold ${
                      c.avg_score >= 7 ? 'text-green-600 dark:text-green-400' : c.avg_score >= 4 ? 'text-amber-600 dark:text-amber-400' : 'text-red-600 dark:text-red-400'
                    }`}>{c.avg_score}</td>
                  ))}
                </tr>
                <tr className="border-b border-zinc-50 dark:border-zinc-800/50">
                  <td className="py-2 px-3 text-zinc-500">Тактики</td>
                  {comparison.map((c) => <td key={c.opponent_id} className="py-2 px-3 text-xs">{c.tactics.join(', ') || '—'}</td>)}
                </tr>
                <tr className="border-b border-zinc-50 dark:border-zinc-800/50">
                  <td className="py-2 px-3 text-zinc-500">Сильные стороны</td>
                  {comparison.map((c) => <td key={c.opponent_id} className="py-2 px-3 text-xs">{c.strengths.join(', ') || '—'}</td>)}
                </tr>
                <tr>
                  <td className="py-2 px-3 text-zinc-500">Слабости</td>
                  {comparison.map((c) => <td key={c.opponent_id} className="py-2 px-3 text-xs">{c.weaknesses.join(', ') || '—'}</td>)}
                </tr>
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  )
}

function RecommendationsTab({ opponentId }: { opponentId: number }) {
  const { data, isLoading } = useQuery<{ recommendations: string }>({
    queryKey: ['aiRecommendations', opponentId],
    queryFn: () => fetch(`/api/negotiations/opponents/${opponentId}/ai-recommendations`).then((r) => r.json()),
    enabled: !!opponentId,
  })

  if (isLoading) {
    return (
      <Card className="p-8 text-center">
        <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin mx-auto mb-3" />
        <p className="text-sm text-zinc-400">AI анализирует профиль оппонента...</p>
      </Card>
    )
  }

  const text = data?.recommendations ?? ''

  if (!text) {
    return (
      <Card className="p-8 text-center">
        <Sparkles className="w-8 h-8 text-zinc-300 mx-auto mb-2" />
        <p className="text-sm text-zinc-500">Нет рекомендаций. Сначала сформируйте профиль оппонента.</p>
      </Card>
    )
  }

  const items = text.split('\n').filter((l) => l.trim())

  return (
    <Card className="p-6">
      <h3 className="text-sm font-medium text-zinc-500 mb-4">Рекомендации AI</h3>
      <div className="space-y-3">
        {items.map((line, i) => (
          <div key={i} className="flex items-start gap-3 p-3 rounded-lg bg-blue-50 dark:bg-blue-900/10 border border-blue-100 dark:border-blue-900/30">
            <Sparkles className="w-4 h-4 text-blue-500 mt-0.5 shrink-0" />
            <p className="text-sm text-zinc-700 dark:text-zinc-300">{line.replace(/^\d+[\.\)]\s*/, '')}</p>
          </div>
        ))}
      </div>
    </Card>
  )
}
