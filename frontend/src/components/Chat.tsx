import { useState, useRef, useEffect, Suspense, lazy } from 'react'
import { useNavigate } from 'react-router-dom'
import { User, Bot, Send, Loader2, Trash2, ArrowRight } from 'lucide-react'
import { Button, Input } from './ui'
import { useChatMutation } from '../hooks'
import type { NavigationLink } from '../api/types'

const AutoChart = lazy(() => import('./AutoChart'))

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

const quickQuestions = [
  'Сколько пека закупили за квартал?',
  'Какой % брака по ТУ?',
  'Тренд цен за 6 месяцев',
  'Какие контракты заканчиваются?',
  'Топ поставщиков по объёму',
  'Где мало пека на складе?',
]

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>(loadMessages)
  const [input, setInput] = useState('')
  const messagesEnd = useRef<HTMLDivElement>(null)
  const chatMutation = useChatMutation()
  const navigate = useNavigate()

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  useEffect(() => {
    saveMessages(messages)
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || chatMutation.isPending) return
    const question = input.trim()
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: question }])

    chatMutation.mutate(
      { question },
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

  return (
    <div className="flex flex-col h-full bg-background dark:bg-background-dark">
      {/* Section label */}
      <div className="px-4 sm:px-8 pt-4 pb-2 flex items-center justify-between">
        <p className="text-xs font-medium uppercase tracking-wider text-neutral-400">AI-ассистент</p>
        {messages.length > 0 && (
          <button
            onClick={clearChat}
            className="text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-200 transition-colors"
            aria-label="Очистить историю чата"
          >
            <Trash2 size={14} />
          </button>
        )}
      </div>

      {/* Quick Questions */}
      <div className="px-4 sm:px-8 pb-4">
        <div className="flex gap-2 overflow-x-auto sm:flex-wrap sm:overflow-visible pb-1 sm:pb-0 stagger-children">
          {quickQuestions.map((q) => (
            <div key={q}>
              <Button
                variant="outline"
                className="whitespace-nowrap text-sm shrink-0"
                onClick={() => setInput(q)}
                disabled={loading}
              >
                {q}
              </Button>
            </div>
          ))}
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-auto px-4 sm:px-8 space-y-4">
        {messages.length === 0 && !loading && (
          <div className="flex items-center justify-center h-full">
            <p className="text-sm text-neutral-400">
              Задайте вопрос о закупках пека, кокса или логистике
            </p>
          </div>
        )}

        {messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'} animate-[fadeIn_0.25s_ease-out]`}
            >
              <div className={`flex items-end gap-2 max-w-[80%] ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                {/* Avatar */}
                <div className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 ${
                  msg.role === 'user'
                    ? 'bg-neutral-900 dark:bg-white text-white dark:text-neutral-900'
                    : 'bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 text-neutral-500'
                }`}>
                  {msg.role === 'user' ? <User size={14} /> : <Bot size={14} />}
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
                      <summary className={`text-xs cursor-pointer hover:underline ${
                        msg.role === 'user' ? 'text-neutral-400' : 'text-neutral-400'
                      }`}>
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

        {loading && (
          <div className="flex justify-start animate-[fadeIn_0.25s_ease-out]">
            <div className="flex items-end gap-2">
              <div className="w-7 h-7 rounded-full flex items-center justify-center bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 text-neutral-500 shrink-0">
                <Bot size={14} />
              </div>
              <div className="bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-2xl rounded-bl-md px-4 py-3">
                <div className="flex items-center gap-2 animate-pulse">
                  <Loader2 size={14} className="animate-spin text-neutral-400" />
                  <span className="text-sm text-neutral-400">Думаю...</span>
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
            onClick={handleSend}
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
