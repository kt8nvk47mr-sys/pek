import { useState, useRef, useEffect, Suspense, lazy } from 'react'
import { useNavigate } from 'react-router-dom'
import { User, Send, Loader2, Trash2, ArrowRight, Bot, Plus, MessageSquare, X } from 'lucide-react'
import { Button, Input } from '../components/ui'
import { useChatStream } from '../hooks/useChatStream'
import { getHealthStatus, getChatSessions, createChatSession, getChatMessages, deleteChatSession, type ChatHistorySession } from '../api/client'
import { useAuth } from '../context/AuthContext'

const AutoChart = lazy(() => import('../components/AutoChart'))

export default function Chat() {
  const [input, setInput] = useState('')
  const [isDemo, setIsDemo] = useState(false)
  const [demoDismissed, setDemoDismissed] = useState(false)
  const [sessions, setSessions] = useState<ChatHistorySession[]>([])
  const [showSidebar, setShowSidebar] = useState(false)
  const messagesEnd = useRef<HTMLDivElement>(null)
  const navigate = useNavigate()
  const { isAuthenticated } = useAuth()
  const {
    messages, isStreaming, sendMessage, clearMessages, setMessages,
    sessionId, setSessionId,
  } = useChatStream([])

  const hasMessages = messages.length > 0

  // Load sessions on mount
  useEffect(() => {
    if (isAuthenticated) {
      getChatSessions()
        .then((res) => setSessions(res.sessions))
        .catch(() => {})
    }
  }, [isAuthenticated])

  useEffect(() => {
    getHealthStatus().then((res) => {
      setIsDemo(res.demo_mode === true)
    }).catch(() => {})
  }, [])

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleNewSession = async () => {
    if (!isAuthenticated) return
    try {
      const session = await createChatSession()
      setSessionId(session.id)
      clearMessages()
      setSessions((prev) => [session, ...prev])
    } catch { /* ignore */ }
  }

  const handleLoadSession = async (id: string) => {
    if (!isAuthenticated) return
    try {
      const msgs = await getChatMessages(id)
      setSessionId(id)
      setMessages(msgs.map((m) => ({
        role: m.role,
        content: m.content,
        sql: m.sql,
        data: m.data,
        navigation: m.navigation,
      })))
    } catch { /* ignore */ }
  }

  const handleDeleteSession = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    try {
      await deleteChatSession(id)
      setSessions((prev) => prev.filter((s) => s.id !== id))
      if (sessionId === id) {
        setSessionId(null)
        clearMessages()
      }
    } catch { /* ignore */ }
  }

  const handleSend = async (question?: string) => {
    const q = question ?? input.trim()
    if (!q || isStreaming) return
    setInput('')

    // Auto-create session if needed
    if (!sessionId && isAuthenticated) {
      try {
        const session = await createChatSession()
        setSessionId(session.id)
        setSessions((prev) => [session, ...prev])
      } catch { /* ignore */ }
    }

    await sendMessage(q)
  }

  const loading = isStreaming

  const clearChat = () => {
    clearMessages()
    setSessionId(null)
  }

  // === WELCOME MODE ===
  const regularQuestions = [
    'Сколько ПЭКа закупили за квартал?',
    'Тренд цен за 6 месяцев',
    'Топ поставщиков',
    'Остатки на складах',
    'Просроченные поставки',
    'Бюджет vs факт',
    'Лучшие контракты',
    'Динамика цен на кокс',
  ]
  if (!hasMessages && !loading) {
    return (
      <div className="flex flex-col h-full bg-background dark:bg-background-dark animate-fade-in">
        <div className="flex flex-col items-center justify-center h-full px-4 select-none">
          {isDemo && !demoDismissed && (
            <div className="mb-6 flex items-center gap-2 px-4 py-2 rounded-full bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800/50 relative pr-8">
              <span className="text-xs text-blue-600 dark:text-blue-400">
                Демо-режим · Подключите OPENAI_API_KEY для реальных ответов
              </span>
              <button
                onClick={() => setDemoDismissed(true)}
                className="absolute right-2 p-1 rounded-full hover:bg-blue-100 dark:hover:bg-blue-800/30 text-blue-400 hover:text-blue-600 dark:hover:text-blue-300 transition-colors"
                aria-label="Закрыть"
              >
                <X size={12} />
              </button>
            </div>
          )}
          <Bot size={48} className="text-blue-500 dark:text-blue-400 mb-6" strokeWidth={1} />
          <p className="text-neutral-500 dark:text-neutral-400 text-sm mb-8 max-w-xs text-center">
            Задайте вопрос по закупкам
          </p>
          <div className="w-full max-w-lg">
            <div className="flex items-center bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-lg">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                placeholder="Спросите о закупках ПЭКа, кокса, логистике..."
                disabled={loading}
                className="flex-1 px-5 py-4 bg-transparent text-sm text-neutral-800 dark:text-neutral-200 placeholder:text-neutral-400 focus:outline-none rounded-2xl"
                autoFocus
              />
              <button
                onClick={() => handleSend()}
                disabled={loading || !input.trim()}
                className="mr-2 p-3 rounded-xl bg-blue-500 hover:bg-blue-600 disabled:bg-neutral-300 dark:disabled:bg-neutral-700 text-white transition-colors disabled:cursor-not-allowed"
              >
                <Send size={16} />
              </button>
            </div>
          </div>
          <div className="mt-6 flex flex-wrap justify-center gap-2 max-w-2xl">
            {regularQuestions.map((q) => (
              <button
                key={q}
                onClick={() => { setInput(q) }}
                className="px-3 py-1.5 text-xs text-neutral-500 dark:text-neutral-400 bg-neutral-100 dark:bg-neutral-800/50 hover:bg-neutral-200 dark:hover:bg-neutral-700 rounded-full transition-colors border border-neutral-200 dark:border-neutral-700/50"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      </div>
    )
  }

  // === CHAT MODE ===
  return (
    <div className="flex h-full bg-background dark:bg-background-dark">
      {/* Session Sidebar */}
      {showSidebar && isAuthenticated && (
        <div className="w-64 border-r border-neutral-200 dark:border-neutral-700 bg-white dark:bg-neutral-900 flex flex-col">
          <div className="p-3 border-b border-neutral-200 dark:border-neutral-700">
            <button
              onClick={handleNewSession}
              className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-blue-500 hover:bg-blue-600 text-white text-sm font-medium transition-colors"
            >
              <Plus size={14} />
              Новый чат
            </button>
          </div>
          <div className="flex-1 overflow-auto p-2 space-y-1">
            {sessions.map((session) => (
              <button
                key={session.id}
                onClick={() => handleLoadSession(session.id)}
                className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors group ${
                  sessionId === session.id
                    ? 'bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300'
                    : 'hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-600 dark:text-neutral-400'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="truncate">{session.title || 'Без названия'}</span>
                  <button
                    onClick={(e) => handleDeleteSession(session.id, e)}
                    className="opacity-0 group-hover:opacity-100 p-1 hover:bg-neutral-200 dark:hover:bg-neutral-700 rounded transition-opacity"
                    aria-label="Удалить чат"
                  >
                    <Trash2 size={12} />
                  </button>
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <div className="px-4 sm:px-8 pt-4 pb-2 flex items-center justify-between">
          <div className="flex items-center gap-3">
            {isAuthenticated && (
              <button
                onClick={() => setShowSidebar(!showSidebar)}
                className="p-2 rounded-lg text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-200 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors"
                aria-label="Сессии чата"
              >
                <MessageSquare size={16} />
              </button>
            )}
            <div className="w-10 h-10 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center">
              <Bot size={20} className="text-blue-600 dark:text-blue-400" />
            </div>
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
                      : <Bot size={14} />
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
                <div className="w-7 h-7 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center">
                  <Bot size={14} className="text-blue-600 dark:text-blue-400" />
                </div>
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
