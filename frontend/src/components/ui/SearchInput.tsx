import { useDebounce } from '../../hooks/useDebounce'

interface SearchInputProps {
  onChange: (value: string) => void
  placeholder?: string
  debounceMs?: number
}

export function SearchInput({ onChange, placeholder = 'Поиск...', debounceMs = 300 }: SearchInputProps) {
  const { local, handleChange, reset } = useDebounce(onChange, debounceMs)

  return (
    <div className="relative">
      <svg
        className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-zinc-400 pointer-events-none"
        fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}
      >
        <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
      </svg>
      <input
        type="text"
        value={local}
        onChange={(e) => handleChange(e.target.value)}
        placeholder={placeholder}
        aria-label={placeholder}
        className="w-full pl-9 pr-4 py-2 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-600 text-zinc-800 dark:text-zinc-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-zinc-500 focus:border-transparent transition-all duration-200 placeholder:text-zinc-400 dark:placeholder:text-zinc-500"
      />
      {local && (
        <button
          onClick={reset}
          className="absolute right-3 top-1/2 -translate-y-1/2 text-zinc-400 hover:text-zinc-600 dark:hover:text-zinc-300 transition-colors"
          aria-label="Очистить поиск"
        >
          ×
        </button>
      )}
    </div>
  )
}
