import { useState, useRef, useEffect, Suspense, lazy } from 'react'
import { useNavigate } from 'react-router-dom'
import { User, Send, Loader2, Trash2, ArrowRight } from 'lucide-react'
import { Button, Input } from '../components/ui'
import { useChatMutation } from '../hooks'
import { getHealthStatus } from '../api/client'
import type { NavigationLink } from '../api/types'
import { MascotAvatar } from '../mascot/MascotAvatar'
import { MascotWelcome } from '../mascot/MascotWelcome'
import { useMascotState } from '../mascot/useMascotState'
import { DemoModal, hasSeenDemoModal } from '../components/DemoModal'

const AutoChart = lazy(() => import('../components/AutoChart'))

interface Message {
  role: 'user' | 'assistant'
  content: string
  sql?: string
  data?: Record<string, unknown>[]
  navigation?: NavigationLink[]
}

const STORAGE_KEY = 'genbi-chat-history'
const MAX_STORED_MESSAGES = 100

function loadMessages(): Message[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? JSON.parse(raw) : []
  } catch {
    return []
  }
}

function saveMessages(msgs: Message[]) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(msgs.slice(-MAX_STORED_MESSAGES)))
  } catch { /* quota exceeded — silently drop */ }
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>(loadMessages)
  const [input, setInput] = useState('')
  const [isDemo, setIsDemo] = useState(false)
  const [showDemoModal, setShowDemoModal] = useState(false)
  const messagesEnd = useRef<HTMLDivElement>(null)
  const chatMutation = useChatMutation()
  const navigate = useNavigate()

  const hasMessages = messages.length > 0
  const hasError = messages.length > 0 && messages[messages.length - 1].role === 'assistant' && messages[messages.length - 1].content.startsWith('Ошибка')

  const mascotState = useMascotState({
    isPending: chatMutation.isPending,
    hasMessages,
    hasError,
    inputLength: input.length,
  })

  useEffect(() => {
    getHealthStatus().then((res) => {
      const demo = res.demo_mode === true
      setIsDemo(demo)
      if (demo && !hasSeenDemoModal()) {
        setShowDemoModal(true)
      }
    }).catch(() => {})
  }, [])

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  useEffect(() => {
    saveMessages(messages)
  }, [messages])

  const handleSend = async (question?: string) => {
    const q = question ?? input.trim()
    if (!q || chatMutation.isPending) return
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: q }])

    chatMutation.mutate(
      { question: q },
      {
        onSuccess: (res) => {
          const data = res
          setMessages((prev) => [
            ...prev,
            {
              role: 'assistant',
              content: data.answer || data.error || 'Нет ответа',
              sql: data.sql ?? undefined,
              data: data.data ?? undefined,
              navigation: data.navigation ?? undefined,
            },
          ])
        },
        onError: (err) => {
          setMessages((prev) => [
            ...prev,
            { role: 'assistant', content: `Ошибка: ${err instanceof Error ? err.message : String(err)}` },
          ])
        },
      }
    )
  }

  const loading = chatMutation.isPending

  const clearChat = () => {
    setMessages([])
    localStorage.removeItem(STORAGE_KEY)
  }

  // === WELCOME MODE ===
  if (!hasMessages && !loading) {
    return (
      <div className="flex flex-col h-full bg-background dark:bg-background-dark animate-fade-in">
        <DemoModal isOpen={showDemoModal} onClose={() => setShowDemoModal(false)} />
        <MascotWelcome onSend={handleSend} isLoading={loading} isDemo={isDemo} />
      </div>
    )
  }

  // === CHAT MODE ===
  return (
    <div className="flex flex-col h-full bg-background dark:bg-background-dark">
      {/* Header */}
      <div className="px-4 sm:px-8 pt-4 pb-2 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <MascotAvatar size={40} state={mascotState} />
          <p className="text-xs font-medium uppercase tracking-wider text-neutral-400">Ассистент</p>
        </div>
        {hasMessages && (
          <button
            onClick={clearChat}
            className="text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-200 transition-colors"
            aria-label="Очистить историю чата"
          >
            <Trash2 size={14} />
          </button>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-auto px-4 sm:px-8 space-y-4">
        {messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in`}
            >
              <div className={`flex items-end gap-2 max-w-[80%] ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                {/* Avatar */}
                <div className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 ${
                  msg.role === 'user'
                    ? 'bg-neutral-900 dark:bg-white text-white dark:text-neutral-900'
                    : ''
                }`}>
                  {msg.role === 'user'
                    ? <User size={14} />
                    : <MascotAvatar size={28} state={i === messages.length - 1 && msg.role === 'assistant' ? mascotState : 'idle'} />
                  }
                </div>

                {/* Bubble */}
                <div className={`rounded-2xl px-4 py-3 ${
                  msg.role === 'user'
                    ? 'bg-neutral-900 dark:bg-white text-white dark:text-neutral-900 rounded-br-md'
                    : 'bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 text-neutral-800 dark:text-neutral-200 rounded-bl-md'
                }`}>
                  <div className="whitespace-pre-wrap text-sm leading-relaxed">{msg.content}</div>

                  {msg.sql && (
                    <details className="mt-2">
                      <summary className="text-xs cursor-pointer hover:underline text-neutral-400">
                        SQL
                      </summary>
                      <pre className="mt-2 p-3 rounded-xl text-xs overflow-x-auto font-mono bg-neutral-50 dark:bg-neutral-900 text-neutral-700 dark:text-neutral-300 border border-neutral-100 dark:border-neutral-700">
                        {msg.sql}
                      </pre>
                    </details>
                  )}

                  {msg.data && msg.data.length > 0 && (
                    <div className="mt-3">
                      <Suspense fallback={null}>
                        <AutoChart data={msg.data} />
                      </Suspense>

                      <div className="overflow-x-auto">
                        <table className="text-xs w-full border-collapse">
                          <caption className="sr-only">Результаты запроса</caption>
                          <thead>
                            <tr className="border-b border-neutral-200 dark:border-neutral-700">
                              {Object.keys(msg.data[0]).map((key) => (
                                <th key={key} className="px-3 py-2 text-left font-medium text-neutral-500 dark:text-neutral-400">
                                  {key}
                                </th>
                              ))}
                            </tr>
                          </thead>
                          <tbody>
                            {msg.data.slice(0, 10).map((row, j) => (
                              <tr key={j} className="border-b border-neutral-100 dark:border-neutral-700/50 hover:bg-neutral-50 dark:hover:bg-neutral-700/30 transition-colors">
                                {Object.values(row).map((val, k) => (
                                  <td key={k} className="px-3 py-2 text-neutral-600 dark:text-neutral-300">
                                    {String(val ?? '')}
                                  </td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                        {msg.data.length > 10 && (
                          <p className="text-xs mt-2 text-neutral-400">
                            ...ещё {msg.data.length - 10} строк
                          </p>
                        )}
                      </div>
                    </div>
                  )}

                  {msg.navigation && msg.navigation.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-2">
                      {msg.navigation.map((link) => (
                        <button
                          key={link.path}
                          onClick={() => navigate(link.path)}
                          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium
                            bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300
                            border border-blue-200 dark:border-blue-800
                            hover:bg-blue-100 dark:hover:bg-blue-900/50 transition-colors cursor-pointer"
                        >
                          {link.label}
                          <ArrowRight size={12} />
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}

        {/* Thinking indicator */}
        {loading && (
          <div className="flex justify-start animate-fade-in">
            <div className="flex items-end gap-2">
              <MascotAvatar size={28} state="thinking" />
              <div className="bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-2xl rounded-bl-md px-4 py-3">
                <div className="flex items-center gap-2">
                  <ThinkingDots />
                  <span className="text-sm text-neutral-400">Анализирую...</span>
                </div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEnd} />
      </div>

      {/* Input */}
      <div className="px-4 sm:px-8 py-4 border-t border-neutral-200 dark:border-neutral-700/50">
        <div className="flex gap-3 items-center">
          <Input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Спросите о закупках..."
            disabled={loading}
            className="flex-1"
            aria-label="Введите вопрос"
          />
          <Button
            variant="primary"
            onClick={() => handleSend()}
            disabled={loading || !input.trim()}
            className="shrink-0 px-4"
          >
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
          </Button>
        </div>
      </div>
    </div>
  )
}

// Анимированные точки- "думает"
function ThinkingDots() {
  return (
    <div className="flex items-center gap-1">
      {[0, 1, 2].map((i) => (
        <svg key={i} viewBox="0 0 8 8" width="8" height="8">
          <circle cx="4" cy="4" r="2.5" fill="#3B82F6" opacity="0.3">
            <animate
              attributeName="opacity"
              values="0.3;1;0.3"
              dur="1.2s"
              begin={`${i * 0.2}s`}
              repeatCount="indefinite"
            />
            <animate
              attributeName="r"
              values="2;3;2"
              dur="1.2s"
              begin={`${i * 0.2}s`}
              repeatCount="indefinite"
            />
          </circle>
        </svg>
      ))}
    </div>
  )
}
