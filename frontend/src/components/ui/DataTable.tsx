import { ReactNode } from 'react'
import { SortIcon } from './SortIcon'

export interface Column<T> {
  key: string
  label: string
  align?: 'left' | 'center' | 'right'
  sortable?: boolean
  render?: (item: T) => ReactNode
}

interface DataTableProps<T> {
  columns: Column<T>[]
  data: T[]
  sortKey?: string
  sortDir?: 'asc' | 'desc'
  onSort?: (key: string) => void
  emptyMessage?: string
  emptyIcon?: ReactNode
  footer?: ReactNode
}

export function DataTable<T extends object>({
  columns,
  data,
  sortKey,
  sortDir,
  onSort,
  emptyMessage = 'Нет данных',
  emptyIcon,
  footer,
}: DataTableProps<T>) {
  return (
    <div className="overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full">
          <caption className="sr-only">{emptyMessage}</caption>
          <thead>
            <tr className="border-b border-zinc-100 dark:border-zinc-800">
              {columns.map((col) => (
                <th
                  key={col.key}
                  onClick={col.sortable && onSort ? () => onSort(col.key) : undefined}
                  aria-sort={sortKey === col.key ? (sortDir === 'asc' ? 'ascending' : 'descending') : 'none'}
                  className={`px-5 py-4 text-xs font-medium text-zinc-500 uppercase tracking-wider ${
                    col.sortable ? 'cursor-pointer hover:text-zinc-700 dark:hover:text-zinc-300 select-none' : ''
                  } transition-colors ${col.align === 'right' ? 'text-right' : col.align === 'center' ? 'text-center' : 'text-left'}`}
                >
                  <span className="inline-flex items-center gap-1">
                    {col.label}
                    {col.sortable && sortKey && (
                      <SortIcon active={sortKey === col.key} direction={sortDir || 'asc'} />
                    )}
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.map((item, i) => (
              <tr key={i} className="border-b border-zinc-50 dark:border-zinc-800/50 hover:bg-zinc-50 dark:hover:bg-zinc-800/30 transition-colors">
                {columns.map((col) => (
                  <td
                    key={col.key}
                    className={`px-5 py-4 ${col.align === 'right' ? 'text-right' : col.align === 'center' ? 'text-center' : 'text-left'}`}
                  >
                    {col.render ? col.render(item) : String((item as Record<string, unknown>)[col.key] ?? '')}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {data.length === 0 && (
        <div className="p-12 text-center">
          {emptyIcon && <div className="mb-3">{emptyIcon}</div>}
          <p className="text-sm text-zinc-500">{emptyMessage}</p>
        </div>
      )}
      {footer && <div className="px-5">{footer}</div>}
    </div>
  )
}
