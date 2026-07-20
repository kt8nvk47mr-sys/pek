import { useState, useMemo } from 'react'
import { Package, AlertTriangle, ArrowUpDown, ArrowUp, ArrowDown } from 'lucide-react'
import type { InventoryFilters } from '../api/types'
import ExportButton from './ExportButton'
import Pagination from './Pagination'
import SearchInput from './SearchInput'
import { Card, Badge } from './ui'
import { useInventory, useInventorySparkline } from '../hooks'
import Sparkline from './shared/Sparkline'
import { PAGE_SIZE } from '../lib/constants'

type SortKey = 'plant' | 'warehouse' | 'material_type' | 'material_grade' | 'volume_tons' | 'min_safety_stock_tons' | 'days_of_stock'
type SortDir = 'asc' | 'desc'

function SortIcon({ col, sortKey, sortDir }: { col: SortKey; sortKey: SortKey; sortDir: SortDir }) {
  if (sortKey !== col) return <ArrowUpDown size={12} className="opacity-30" />
  return sortDir === 'asc' ? <ArrowUp size={12} /> : <ArrowDown size={12} />
}

export default function Inventory() {
  const [page, setPage] = useState(1)
  const [filters, setFilters] = useState<InventoryFilters>({})
  const [sortKey, setSortKey] = useState<SortKey>('plant')
  const [sortDir, setSortDir] = useState<SortDir>('asc')

  const { data } = useInventory(page, PAGE_SIZE, filters)
  const { data: sparklineRaw = [] } = useInventorySparkline()
  const items = data?.items ?? []
  const total = data?.total ?? 0

  // Group sparkline data by warehouse key
  const sparklineMap = useMemo(() => {
    const map = new Map<string, { date: string; volume_tons: number }[]>()
    for (const row of sparklineRaw) {
      const key = `${row.plant}|${row.warehouse}|${row.material_grade}`
      if (!map.has(key)) map.set(key, [])
      map.get(key)!.push({ date: row.date, volume_tons: row.volume_tons })
    }
    return map
  }, [sparklineRaw])

  const handleSort = (key: SortKey) => {
    if (sortKey === key) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortKey(key)
      setSortDir('asc')
    }
  }

  const sorted = useMemo(() => {
    return [...items].sort((a, b) => {
      const av: unknown = a[sortKey]
      const bv: unknown = b[sortKey]
      if (av == null) return 1
      if (bv == null) return -1
      const cmp = typeof av === 'number' && typeof bv === 'number'
        ? av - bv
        : String(av).localeCompare(String(bv))
      return sortDir === 'asc' ? cmp : -cmp
    })
  }, [items, sortKey, sortDir])

  const updateFilter = <K extends keyof InventoryFilters>(key: K, value: InventoryFilters[K]) => {
    setFilters((prev) => ({ ...prev, [key]: value || undefined }))
    setPage(1)
  }

  const exportParams: Record<string, string> = {}
  if (filters.material_type) exportParams.material_type = filters.material_type
  if (filters.plant) exportParams.plant = filters.plant

  const alerts = items.filter((i) => i.volume_tons < i.min_safety_stock_tons)
  const plants = [...new Set(items.map((i) => i.plant))]

  return (
    <div className="p-6 sm:p-8 animate-[fadeIn_0.4s_ease-out]">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 sm:mb-8">
        <div>
          <h1 className="text-lg font-semibold text-slate-800 dark:text-slate-100 flex items-center gap-2">
            <Package className="w-5 h-5 text-slate-400" />
            Остатки на складах
          </h1>
          <p className="text-sm text-neutral-500 mt-1">Текущие запасы пека и нефтяного кокса</p>
        </div>
        <ExportButton table="inventory" params={exportParams} />
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 mb-6">
        <SearchInput
          onChange={(v) => updateFilter('search', v)}
          placeholder="Поиск по площадке, складу, марке..."
        />
        <div className="flex gap-3">
          <select
            value={filters.material_type || ''}
            onChange={(e) => updateFilter('material_type', e.target.value || undefined)}
            className="flex-1 sm:flex-none px-3 py-2 bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 text-slate-800 dark:text-slate-200 rounded-full text-sm focus:ring-2 focus:ring-slate-300 dark:focus:ring-slate-600 dark:[&>option]:bg-neutral-900 dark:[&>option]:text-slate-200"
            aria-label="Фильтр по материалу"
          >
            <option value="">Все материалы</option>
            <option value="pitch">Пек</option>
            <option value="coke">Кокс</option>
          </select>
          <select
            value={filters.plant || ''}
            onChange={(e) => updateFilter('plant', e.target.value || undefined)}
            className="flex-1 sm:flex-none px-3 py-2 bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 text-slate-800 dark:text-slate-200 rounded-full text-sm focus:ring-2 focus:ring-slate-300 dark:focus:ring-slate-600 dark:[&>option]:bg-neutral-900 dark:[&>option]:text-slate-200"
            aria-label="Фильтр по площадке"
          >
            <option value="">Все площадки</option>
            {plants.map((p) => (
              <option key={p} value={p}>{p}</option>
            ))}
          </select>
        </div>
        <span className="text-xs text-neutral-400 sm:ml-auto">{total} записей</span>
      </div>

      {/* Alerts */}
      {alerts.length > 0 && (
        <div className="mb-6 animate-[fadeIn_0.4s_ease-out]">
          <Card className="p-5 border-red-200 dark:border-red-900/40 bg-red-50/50 dark:bg-red-950/20">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 bg-red-100 dark:bg-red-900/30 rounded-full flex items-center justify-center">
                <AlertTriangle className="w-4 h-4 text-red-600 dark:text-red-400" />
              </div>
              <div>
                <h2 className="text-sm font-semibold text-red-800 dark:text-red-300">
                  Внимание: {alerts.length} склад(ов) ниже уровня безопасности
                </h2>
                <div className="mt-1 space-y-1">
                  {alerts.map((a, i) => (
                    <p key={i} className="text-xs text-red-600 dark:text-red-400">
                      {a.plant} / {a.warehouse}: {a.volume_tons} т (мин. {a.min_safety_stock_tons} т)
                    </p>
                  ))}
                </div>
              </div>
            </div>
          </Card>
        </div>
      )}

      {/* Table */}
      <Card className="overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <caption className="sr-only">Остатки на складах</caption>
            <thead>
              <tr className="border-b border-neutral-100 dark:border-neutral-800">
                {([
                  ['plant', 'Площадка', 'text-left'],
                  ['warehouse', 'Склад', 'text-left'],
                  ['material_type', 'Материал', 'text-left'],
                  ['material_grade', 'Марка', 'text-left'],
                  ['volume_tons', 'Остаток (т)', 'text-right'],
                  ['min_safety_stock_tons', 'Safety Stock', 'text-right'],
                  ['days_of_stock', 'Дней запаса', 'text-right'],
                ] as const).map(([key, label, align]) => (
                  <th
                    key={key}
                    onClick={() => handleSort(key)}
                    aria-sort={sortKey === key ? (sortDir === 'asc' ? 'ascending' : 'descending') : 'none'}
                    className={`px-5 py-4 text-xs font-medium text-neutral-500 uppercase tracking-wider cursor-pointer hover:text-slate-700 dark:hover:text-slate-300 select-none transition-colors ${align}`}
                  >
                    <span className="inline-flex items-center gap-1">
                      {label} <SortIcon col={key} sortKey={sortKey} sortDir={sortDir} />
                    </span>
                  </th>
                ))}
                <th className="px-5 py-4 text-center text-xs font-medium text-neutral-500 uppercase tracking-wider">Тренд</th>
                <th className="px-5 py-4 text-center text-xs font-medium text-neutral-500 uppercase tracking-wider">Статус</th>
              </tr>
            </thead>
            <tbody>
              {sorted.map((item, i) => {
                const isLow = item.volume_tons < item.min_safety_stock_tons
                return (
                  <tr key={i} className={`border-b border-neutral-50 dark:border-neutral-800/50 hover:bg-neutral-50 dark:hover:bg-neutral-800/30 transition-colors ${isLow ? 'bg-red-50/30 dark:bg-red-950/10' : ''}`}>
                    <td className="px-5 py-4">
                      <span className="font-medium text-slate-800 dark:text-slate-200">{item.plant}</span>
                    </td>
                    <td className="px-5 py-4 text-neutral-600 dark:text-neutral-400">{item.warehouse}</td>
                    <td className="px-5 py-4">
                      <Badge variant={item.material_type === 'pitch' ? 'warning' : 'neutral'}>
                        {item.material_type === 'pitch' ? 'Пек' : 'Кокс'}
                      </Badge>
                    </td>
                    <td className="px-5 py-4 text-neutral-600 dark:text-neutral-400">{item.material_grade}</td>
                    <td className="px-5 py-4 text-right font-medium text-slate-800 dark:text-slate-200">
                      {item.volume_tons.toLocaleString()}
                    </td>
                    <td className="px-5 py-4 text-right text-neutral-500">
                      {item.min_safety_stock_tons?.toLocaleString()}
                    </td>
                    <td className="px-5 py-4 text-right">
                      <span className={`font-medium ${item.days_of_stock < 5 ? 'text-amber-600 dark:text-amber-400' : 'text-slate-800 dark:text-slate-200'}`}>
                        {item.days_of_stock?.toFixed(1)}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-center">
                      <Sparkline
                        data={sparklineMap.get(`${item.plant}|${item.warehouse}|${item.material_grade}`) ?? []}
                        color={item.volume_tons < item.min_safety_stock_tons ? '#ef4444' : '#2563EB'}
                      />
                    </td>
                    <td className="px-5 py-4 text-center">
                      {isLow ? (
                        <Badge variant="error">НИЗКИЙ</Badge>
                      ) : (
                        <Badge variant="success">Норма</Badge>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
        {items.length === 0 && (
          <div className="p-12 text-center">
            <Package className="w-10 h-10 text-neutral-300 dark:text-neutral-600 mx-auto mb-3" />
            <p className="text-sm text-neutral-500">Нет данных об остатках</p>
          </div>
        )}
        <div className="px-5">
          <Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />
        </div>
      </Card>
    </div>
  )
}
