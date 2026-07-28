import { useState, useMemo } from 'react'

export interface SortConfig {
  key: string
  dir: 'asc' | 'desc'
}

export function useSortable<T extends Record<string, unknown> | object>(
  data: T[],
  defaultSortKey: string = '',
) {
  const [sortKey, setSortKey] = useState(defaultSortKey)
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc')

  const handleSort = (key: string) => {
    if (sortKey === key) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortKey(key)
      setSortDir('asc')
    }
  }

  const sorted = useMemo(() => {
    if (!sortKey) return data
    return [...data].sort((a, b) => {
      const av: unknown = a[sortKey as keyof T]
      const bv: unknown = b[sortKey as keyof T]
      if (av == null) return 1
      if (bv == null) return -1
      const cmp =
        typeof av === 'number' && typeof bv === 'number'
          ? av - bv
          : String(av).localeCompare(String(bv))
      return sortDir === 'asc' ? cmp : -cmp
    })
  }, [data, sortKey, sortDir])

  const sortConfig: SortConfig = { key: sortKey, dir: sortDir }

  return { sorted, handleSort, sortConfig }
}
