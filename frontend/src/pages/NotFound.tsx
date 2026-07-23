import { Link } from 'react-router-dom'
import { Button } from '../components/ui'

export default function NotFound() {
  return (
    <div className="flex flex-col items-center justify-center h-[60vh] px-4">
      <p className="text-6xl font-bold text-slate-200 dark:text-slate-700 mb-4">404</p>
      <p className="text-lg font-medium text-slate-800 dark:text-slate-200 mb-2">Страница не найдена</p>
      <p className="text-sm text-neutral-500 mb-6">Проверьте URL или вернитесь на главную</p>
      <Link to="/">
        <Button variant="outline">На главную</Button>
      </Link>
    </div>
  )
}
