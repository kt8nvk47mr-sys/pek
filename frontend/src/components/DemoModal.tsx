import { useState, useEffect } from 'react'
import { X, Info } from 'lucide-react'

const DEMO_SEEN_KEY = 'genbi_demo_seen'

interface DemoModalProps {
  isOpen: boolean
  onClose: () => void
}

export function DemoModal({ isOpen, onClose }: DemoModalProps) {
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    if (isOpen) {
      setVisible(true)
    }
  }, [isOpen])

  const handleClose = () => {
    setVisible(false)
    localStorage.setItem(DEMO_SEEN_KEY, 'true')
    onClose()
  }

  if (!visible) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm">
      <div className="relative w-full max-w-md mx-4 bg-white dark:bg-neutral-900 rounded-2xl shadow-2xl border border-neutral-200 dark:border-neutral-700 overflow-hidden">
        <button
          onClick={handleClose}
          className="absolute top-4 right-4 p-1 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors"
        >
          <X size={18} className="text-neutral-500" />
        </button>

        <div className="p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-xl bg-blue-50 dark:bg-blue-900/30">
              <Info size={20} className="text-blue-500" />
            </div>
            <h2 className="text-lg font-semibold text-neutral-900 dark:text-neutral-100">
              Демо-режим
            </h2>
          </div>

          <p className="text-sm text-neutral-600 dark:text-neutral-400 mb-4 leading-relaxed">
            Вы в демо-режиме. Приложение работает с предустановленными ответами — 
            AI-модель не подключена.
          </p>

          <p className="text-sm text-neutral-600 dark:text-neutral-400 mb-6 leading-relaxed">
            Для реальных ответов на основе ваших данных подключите OpenAI API, 
            добавив переменную <code className="px-1.5 py-0.5 bg-neutral-100 dark:bg-neutral-800 rounded text-xs font-mono">OPENAI_API_KEY</code> в файл <code className="px-1.5 py-0.5 bg-neutral-100 dark:bg-neutral-800 rounded text-xs font-mono">.env</code> в корне проекта.
          </p>

          <button
            onClick={handleClose}
            className="w-full py-2.5 px-4 rounded-xl bg-blue-500 hover:bg-blue-600 text-white text-sm font-medium transition-colors duration-200"
          >
            Попробовать демо
          </button>
        </div>
      </div>
    </div>
  )
}

export function hasSeenDemoModal(): boolean {
  return localStorage.getItem(DEMO_SEEN_KEY) === 'true'
}
