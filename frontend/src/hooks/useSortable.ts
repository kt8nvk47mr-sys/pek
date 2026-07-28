import { useState, useMemo, useRef } from 'react'

export interface SortConfig {
  key: string
  dir: 'asc' | 'desc'
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function useSortable<T extends Record<string, any>>(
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

  // Stable ref to avoid re-sorting when caller passes `?? []` on every render
  const dataRef = useRef(data)
  const keyRef = useRef('')
  const nextKey = JSON.stringify(data)
  if (nextKey !== keyRef.current) {
    dataRef.current = data
    keyRef.current = nextKey
  }

  const sorted = useMemo(() => {
    if (!sortKey) return dataRef.current
    return [...dataRef.current].sort((a, b) => {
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
  }, [nextKey, sortKey, sortDir])

  const sortConfig: SortConfig = { key: sortKey, dir: sortDir }

  return { sorted, handleSort, sortConfig }
}
