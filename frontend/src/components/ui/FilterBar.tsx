import { SearchInput } from './SearchInput'

interface FilterOption {
  value: string
  label: string
}

interface FilterBarProps {
  searchPlaceholder?: string
  onSearchChange?: (value: string) => void
  filters?: {
    key: string
    label: string
    options: FilterOption[]
    value: string
    onChange: (value: string) => void
  }[]
  count?: number
}

export function FilterBar({ searchPlaceholder, onSearchChange, filters, count }: FilterBarProps) {
  return (
    <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 mb-6">
      {onSearchChange && (
        <SearchInput
          onChange={onSearchChange}
          placeholder={searchPlaceholder || 'Поиск...'}
        />
      )}
      {filters && filters.length > 0 && (
        <div className="flex flex-wrap gap-3">
          {filters.map((filter) => (
            <select
              key={filter.key}
              value={filter.value}
              onChange={(e) => filter.onChange(e.target.value)}
              className="flex-1 sm:flex-none px-3 py-2 bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-700 text-zinc-800 dark:text-zinc-200 rounded-full text-sm focus:ring-2 focus:ring-zinc-300 dark:focus:ring-zinc-600 dark:[&>option]:bg-zinc-900 dark:[&>option]:text-zinc-200"
              aria-label={filter.label}
            >
              <option value="">{filter.label}</option>
              {filter.options.map((opt) => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
          ))}
        </div>
      )}
      {count !== undefined && (
        <span className="text-xs text-zinc-400 sm:ml-auto">{count} записей</span>
      )}
    </div>
  )
}
