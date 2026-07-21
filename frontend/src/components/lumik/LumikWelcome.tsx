import { useEffect, useState, useRef } from 'react'
import { Info } from 'lucide-react'
import { LumikAvatar, type LumikState } from './LumikAvatar'

interface LumikWelcomeProps {
  onSend: (question: string) => void
  isLoading: boolean
  isDemo?: boolean
}

const greetings = [
  'Люмик на связи. Чем могу помочь?',
  'Готов к работе. Задайте вопрос по закупкам.',
  'Аналитические данные загружены. Спросите о чём угодно.',
  'Система готова. Ожидаю вашего запроса.',
]

const demoQuestions = [
  'Покажи все таблицы в базе данных',
  'Сколько записей в каждой таблице?',
  'Топ-5 поставщиков по объёму закупок',
  'Динамика закупок по месяцам за 2024 год',
  'Средние цены на нефтяной кокс по месяцам',
  'Сравни цены LME и Argus за последний квартал',
  'Распределение качества по поставщикам',
  'План производства по заводам на Q3 2024',
  'Статус отправок по логистике',
  'Факт vs план по статьям бюджета',
  'Активные контракты и их типы ценобразования',
  'Текущие остатки на складах',
]

const regularQuestions = [
  'Сколько ПЭКа закупили за квартал?',
  'Тренд цен за 6 месяцев',
  'Топ поставщиков',
]

export function LumikWelcome({ onSend, isLoading, isDemo = false }: LumikWelcomeProps) {
  const [input, setInput] = useState('')
  const [greeting] = useState(() => greetings[Math.floor(Math.random() * greetings.length)])
  const [state, setState] = useState<LumikState>('idle')
  const [mouseX, setMouseX] = useState(0)
  const inputRef = useRef<HTMLInputElement>(null)

  const questions = isDemo ? demoQuestions : regularQuestions

  useEffect(() => {
    if (isLoading) {
      setState('thinking')
    } else if (input.length > 0) {
      setState('listening')
    } else {
      setState('idle')
    }
  }, [input, isLoading])

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      const normalized = (e.clientX / window.innerWidth - 0.5) * 2
      setMouseX(normalized)
    }
    window.addEventListener('mousemove', handler)
    return () => window.removeEventListener('mousemove', handler)
  }, [])

  const handleSubmit = () => {
    if (!input.trim() || isLoading) return
    onSend(input.trim())
    setInput('')
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  return (
    <div className="flex flex-col items-center justify-center h-full px-4 select-none">
      {/* Demo banner */}
      {isDemo && (
        <div className="mb-6 flex items-center gap-2 px-4 py-2 rounded-full bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800/50">
          <Info size={14} className="text-blue-500" />
          <span className="text-xs text-blue-600 dark:text-blue-400">
            Демо-режим · Подключите OPENAI_API_KEY для реальных ответов
          </span>
        </div>
      )}

      {/* Аватар */}
      <div
        className="relative mb-8"
        style={{
          transform: `translateX(${mouseX * 8}px)`,
          transition: 'transform 0.3s ease-out',
        }}
      >
        <LumikAvatar size={160} state={state} />
        <div
          className="absolute -bottom-4 left-1/2 -translate-x-1/2 w-32 h-4 rounded-full blur-xl"
          style={{
            background: state === 'error'
              ? 'radial-gradient(ellipse, rgba(239,68,68,0.3), transparent)'
              : state === 'thinking'
                ? 'radial-gradient(ellipse, rgba(59,130,246,0.4), transparent)'
                : 'radial-gradient(ellipse, rgba(59,130,246,0.2), transparent)',
            animation: 'breathe 3s ease-in-out infinite',
          }}
        />
      </div>

      {/* Приветствие */}
      <p className="text-neutral-500 dark:text-neutral-400 text-sm mb-8 max-w-xs text-center">
        {isDemo ? 'Попробуйте один из вопросов ниже или введите свой.' : greeting}
      </p>

      {/* Поле ввода */}
      <div className="w-full max-w-lg">
        <div className="relative group">
          <div className="absolute -inset-0.5 bg-gradient-to-r from-blue-500/20 to-blue-400/20 rounded-2xl blur opacity-0 group-hover:opacity-100 group-focus-within:opacity-100 transition-opacity duration-300" />
          <div className="relative flex items-center bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-lg shadow-neutral-200/50 dark:shadow-neutral-900/50">
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={isDemo ? 'Введите вопрос из демо-режима...' : 'Спросите о закупках ПЭКа, кокса, логистике...'}
              disabled={isLoading}
              className="flex-1 px-5 py-4 bg-transparent text-sm text-neutral-800 dark:text-neutral-200 placeholder:text-neutral-400 focus:outline-none rounded-2xl"
              autoFocus
            />
            <button
              onClick={handleSubmit}
              disabled={isLoading || !input.trim()}
              className="mr-2 p-3 rounded-xl bg-blue-500 hover:bg-blue-600 disabled:bg-neutral-300 dark:disabled:bg-neutral-700 text-white transition-colors duration-200 disabled:cursor-not-allowed"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M22 2L11 13" />
                <path d="M22 2L15 22L11 13L2 9L22 2Z" />
              </svg>
            </button>
          </div>
        </div>
      </div>

      {/* Быстрые вопросы */}
      <div className="mt-6 flex flex-wrap justify-center gap-2 max-w-2xl">
        {questions.map((q) => (
          <button
            key={q}
            onClick={() => {
              setInput(q)
              inputRef.current?.focus()
            }}
            className="px-3 py-1.5 text-xs text-neutral-500 dark:text-neutral-400 bg-neutral-100 dark:bg-neutral-800/50 hover:bg-neutral-200 dark:hover:bg-neutral-700 rounded-full transition-colors duration-200 border border-neutral-200 dark:border-neutral-700/50"
          >
            {q}
          </button>
        ))}
      </div>

      <style>{`
        @keyframes breathe {
          0%, 100% { opacity: 0.6; transform: translateX(-50%) scaleX(1); }
          50% { opacity: 1; transform: translateX(-50%) scaleX(1.1); }
        }
      `}</style>
    </div>
  )
}
