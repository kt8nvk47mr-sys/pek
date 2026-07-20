import { AlertTriangle, RefreshCw } from 'lucide-react'
import { Button } from '../ui'

export default function ErrorState({ message, onRetry }: { message?: string; onRetry?: () => void }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 px-4">
      <div className="w-12 h-12 bg-red-50 dark:bg-red-950/30 rounded-full flex items-center justify-center mb-4">
        <AlertTriangle className="w-6 h-6 text-red-500" />
      </div>
      <p className="text-sm font-medium text-slate-800 dark:text-slate-200 mb-1">Что-то пошло не так</p>
      <p className="text-xs text-neutral-500 mb-4 text-center max-w-sm">
        {message || 'Не удалось загрузить данные. Проверьте соединение с сервером.'}
      </p>
      {onRetry && (
        <Button variant="outline" onClick={onRetry}>
          <RefreshCw className="w-4 h-4 mr-1.5" />
          Повторить
        </Button>
      )}
    </div>
  )
}
