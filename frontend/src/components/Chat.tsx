import { useState, useRef, useEffect } from 'react'
import {
  LineChart, Line, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import { sendChat } from '../api/client'
import type { ChatResponse } from '../types'

interface Message {
  role: 'user' | 'assistant'
  content: string
  sql?: string
  data?: Record<string, unknown>[]
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEnd = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || loading) return
    const question = input.trim()
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setLoading(true)

    try {
      const res: ChatResponse = await sendChat(question)
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: res.answer || res.error || 'Нет ответа',
          sql: res.sql ?? undefined,
          data: res.data ?? undefined,
        },
      ])
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Ошибка: ${err}` },
      ])
    } finally {
      setLoading(false)
    }
  }

  const quickQuestions = [
    'Сколько пека закупили за квартал?',
    'Какой % брака по ТУ?',
    'Тренд цен за 6 месяцев',
    'Какие контракты заканчиваются?',
    'Сравнение с рыночными ценами',
    'Топ поставщиков по объёму',
    'Сколько кокса закупили?',
    'Где мало пека на складе?',
    'Какие формулы ценообразования есть?',
    'Сравни базовые цены поставщиков',
    'Динамика средней цены по месяцам',
    'Как менялись рыночные цены?',
  ]

  return (
    <div className="flex flex-col h-full bg-slate-50 dark:bg-slate-900">
      {/* Header */}
      <div className="px-8 py-5 bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
            <span className="text-white text-lg">💬</span>
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-800 dark:text-slate-100">Чат-аналитик</h1>
            <p className="text-sm text-slate-500 dark:text-slate-400">Задайте вопрос на естественном языке</p>
          </div>
        </div>
      </div>

      {/* Quick Questions */}
      <div className="px-4 sm:px-8 py-4 bg-white dark:bg-slate-800 border-b border-slate-100 dark:border-slate-700">
        <p className="text-xs font-medium text-slate-400 dark:text-slate-500 mb-3">БЫСТРЫЕ ВОПРОСЫ</p>
        <div className="flex gap-2 flex-wrap">
          {quickQuestions.map((q) => (
            <button
              key={q}
              onClick={() => setInput(q)}
              className="px-4 py-2 text-sm bg-slate-50 dark:bg-slate-700 border border-slate-200 dark:border-slate-600 rounded-xl hover:bg-blue-50 dark:hover:bg-blue-900/30 hover:border-blue-300 dark:hover:border-blue-600 hover:text-blue-600 dark:hover:text-blue-400 transition-all"
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-auto p-4 sm:p-8 space-y-6">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-purple-600 rounded-3xl flex items-center justify-center mb-4">
              <span className="text-4xl">🤖</span>
            </div>
            <h2 className="text-xl font-semibold text-slate-800 dark:text-slate-100 mb-2">AI-аналитик готов к работе</h2>
            <p className="text-slate-500 dark:text-slate-400 max-w-md">
              Задайте вопрос о закупках пека, кокса, остатках на складе или логистике.
              AI сгенерирует SQL-запрос и покажет результат.
            </p>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[80%] ${msg.role === 'user' ? 'order-2' : ''}`}>
              {/* Avatar */}
              <div className={`flex items-end gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                  msg.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gradient-to-br from-blue-500 to-purple-600 text-white'
                }`}>
                  {msg.role === 'user' ? '👤' : '🤖'}
                </div>

                <div className={`rounded-2xl px-5 py-4 ${
                  msg.role === 'user'
                    ? 'bg-blue-600 text-white rounded-br-md'
                    : 'bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-600 text-slate-800 dark:text-slate-200 rounded-bl-md shadow-sm'
                }`}>
                  <div className="whitespace-pre-wrap text-sm leading-relaxed">{msg.content}</div>

                  {msg.sql && (
                    <details className="mt-3">
                      <summary className={`text-xs cursor-pointer hover:underline ${
                        msg.role === 'user' ? 'text-blue-200' : 'text-slate-400 dark:text-slate-500'
                      }`}>
                        Показать SQL
                      </summary>
                      <pre className={`mt-2 p-3 rounded-xl text-xs overflow-x-auto ${
                        msg.role === 'user' ? 'bg-blue-700 text-blue-100' : 'bg-slate-50 dark:bg-slate-900 text-slate-700 dark:text-slate-300'
                      }`}>
                        {msg.sql}
                      </pre>
                    </details>
                  )}

                  {msg.data && msg.data.length > 0 && (
                    <div className="mt-4">
                      {/* Auto Chart for time-series data */}
                      <AutoChart data={msg.data} />

                      {/* Table */}
                      <div className="overflow-x-auto">
                        <table className="text-xs w-full border-collapse">
                          <thead>
                            <tr className={msg.role === 'user' ? 'bg-blue-700' : 'bg-slate-50 dark:bg-slate-700/50'}>
                              {Object.keys(msg.data[0]).map((key) => (
                                <th key={key} className={`px-3 py-2 text-left font-semibold ${
                                  msg.role === 'user' ? 'text-blue-100' : 'text-slate-600 dark:text-slate-300'
                                }`}>
                                  {key}
                                </th>
                              ))}
                            </tr>
                          </thead>
                          <tbody className={msg.role === 'user' ? '' : 'divide-y divide-slate-100'}>
                            {msg.data.slice(0, 10).map((row, j) => (
                              <tr key={j} className={msg.role === 'user' ? 'border-t border-blue-500' : ''}>
                                {Object.values(row).map((val, k) => (
                                  <td key={k} className={`px-3 py-2 ${
                                    msg.role === 'user' ? 'text-blue-100' : 'text-slate-600'
                                  }`}>
                                    {String(val ?? '')}
                                  </td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                        {msg.data.length > 10 && (
                          <p className={`text-xs mt-2 ${msg.role === 'user' ? 'text-blue-200' : 'text-slate-400'}`}>
                            ...и ещё {msg.data.length - 10} строк
                          </p>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="flex items-end gap-3">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 text-white flex items-center justify-center">
                🤖
              </div>
              <div className="bg-white border border-slate-200 rounded-2xl rounded-bl-md px-5 py-4 shadow-sm">
                <div className="flex items-center gap-3">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                  <span className="text-sm text-slate-500">Анализирую данные...</span>
                </div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEnd} />
      </div>

      {/* Input */}
      <div className="px-4 sm:px-8 py-4 sm:py-5 bg-white dark:bg-slate-800 border-t border-slate-200 dark:border-slate-700">
        <div className="flex gap-3">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Задайте вопрос о закупках..."
            className="flex-1 px-5 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-600 text-slate-800 dark:text-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all placeholder:text-slate-400 dark:placeholder:text-slate-500"
            disabled={loading}
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="px-6 py-3 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-xl text-sm font-semibold hover:from-blue-700 hover:to-blue-800 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-blue-500/30"
          >
            {loading ? '...' : 'Отправить'}
          </button>
        </div>
      </div>
    </div>
  )
}

// ── Auto Chart ──────────────────────────────────────────────────────────────

const TIME_RE = /^(month|date|period|year|quarter|day)$/i
const COLORS = ['#3b82f6', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6', '#06b6d4']

function AutoChart({ data }: { data: Record<string, unknown>[] }) {
  if (data.length < 2) return null
  const keys = Object.keys(data[0])

  const timeKey = keys.find((k) => TIME_RE.test(k))
  if (!timeKey) return null

  const valueKeys = keys.filter((k) => {
    if (k === timeKey) return false
    const v = data[0][k]
    return typeof v === 'number' || (typeof v === 'string' && v !== '' && !isNaN(Number(v)))
  })
  if (valueKeys.length === 0) return null

  const chartData = data.map((row) => {
    const r: Record<string, string | number> = { [timeKey]: String(row[timeKey] ?? '') }
    for (const vk of valueKeys) {
      const v = row[vk]
      r[vk] = typeof v === 'number' ? v : Number(v) || 0
    }
    return r
  })

  const Chart = chartData.length <= 8 ? BarChart : LineChart

  return (
    <div className="mb-3 bg-slate-50 rounded-xl p-3 border border-slate-100">
      <p className="text-[10px] text-slate-400 mb-2 uppercase tracking-wide font-medium">График</p>
      <ResponsiveContainer width="100%" height={Math.min(250, 120 + chartData.length * 12)}>
        <Chart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey={timeKey} tick={{ fontSize: 10, fill: '#64748b' }} />
          <YAxis tick={{ fontSize: 10, fill: '#64748b' }} />
          <Tooltip contentStyle={{ backgroundColor: 'white', border: '1px solid #e2e8f0', borderRadius: '10px', fontSize: '12px' }} />
          {valueKeys.length > 1 && <Legend />}
          {valueKeys.map((vk, i) => (
            chartData.length <= 8
              ? <Bar key={vk} dataKey={vk} fill={COLORS[i % COLORS.length]} radius={[4, 4, 0, 0]} />
              : <Line key={vk} type="monotone" dataKey={vk} stroke={COLORS[i % COLORS.length]} strokeWidth={2} dot={{ r: 3 }} />
          ))}
        </Chart>
      </ResponsiveContainer>
    </div>
  )
}
