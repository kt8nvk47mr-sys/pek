import { useState, useMemo } from 'react'
import { Truck, Clock, ArrowUpDown, ArrowUp, ArrowDown, LayoutGrid } from 'lucide-react'
import type { LogisticsFilters } from '../api/types'
import ExportButton from './ExportButton'
import Pagination from './Pagination'
import SearchInput from './SearchInput'
import { Card, Badge } from './ui'
import { useLogistics, useLogisticsCounts } from '../hooks'
import { PAGE_SIZE } from '../lib/constants'

const STATUS_CONFIG: Record<string, { label: string; color: string; bg: string; variant: 'success' | 'warning' | 'error' | 'neutral' }> = {
  pending: { label: 'Ожидает', color: 'text-slate-600', bg: 'bg-slate-100', variant: 'neutral' },
  shipped: { label: 'Отгружен', color: 'text-blue-600', bg: 'bg-blue-100', variant: 'neutral' },
  in_transit: { label: 'В пути', color: 'text-amber-600', bg: 'bg-amber-100', variant: 'warning' },
  arrived: { label: 'Прибыл', color: 'text-emerald-600', bg: 'bg-emerald-100', variant: 'success' },
  delayed: { label: 'Задержан', color: 'text-red-600', bg: 'bg-red-100', variant: 'error' },
  cancelled: { label: 'Отменён', color: 'text-slate-500', bg: 'bg-slate-100', variant: 'neutral' },
}

type SortKey = 'purchase_id' | 'ship_date' | 'eta_date' | 'transporter' | 'current_status' | 'deviation_days'
type SortDir = 'asc' | 'desc'

function SortIcon({ col, sortKey, sortDir }: { col: SortKey; sortKey: SortKey; sortDir: SortDir }) {
  if (sortKey !== col) return <ArrowUpDown size={12} className="opacity-30" />
  return sortDir === 'asc' ? <ArrowUp size={12} /> : <ArrowDown size={12} />
}

export default function Logistics() {
  const [page, setPage] = useState(1)
  const [filters, setFilters] = useState<LogisticsFilters>({})
  const [sortKey, setSortKey] = useState<SortKey>('eta_date')
  const [sortDir, setSortDir] = useState<SortDir>('asc')
  const [view, setView] = useState<'table' | 'gantt'>('table')

  const { data } = useLogistics(page, PAGE_SIZE, filters)
  const { data: statusCounts } = useLogisticsCounts()
  const items = data?.items ?? []
  const total = data?.total ?? 0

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

  const updateFilter = <K extends keyof LogisticsFilters>(key: K, value: LogisticsFilters[K]) => {
    setFilters((prev) => ({ ...prev, [key]: value || undefined }))
    setPage(1)
  }

  const toggleStatus = (status: string) => {
    setFilters((prev) => ({ ...prev, status: prev.status === status ? undefined : status }))
    setPage(1)
  }

  const exportParams: Record<string, string> = {}
  if (filters.status) exportParams.status = filters.status

  const delayed = items.filter((i) => i.current_status === 'delayed' || (i.deviation_days && i.deviation_days > 0))

  return (
    <div className="p-6 sm:p-8 animate-[fadeIn_0.4s_ease-out]">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 sm:mb-8">
        <div>
          <h1 className="text-lg font-semibold text-slate-800 dark:text-slate-100 flex items-center gap-2">
            <Truck className="w-5 h-5 text-slate-400" />
            Логистика
          </h1>
          <p className="text-sm text-neutral-500 mt-1">Трекинг поставок пека и нефтяного кокса</p>
        </div>
        <ExportButton table="logistics" params={exportParams} />
        <button
          onClick={() => setView(view === 'table' ? 'gantt' : 'table')}
          className="flex items-center gap-1.5 px-3 py-2 text-sm rounded-lg border border-neutral-200 dark:border-neutral-700 hover:bg-neutral-50 dark:hover:bg-neutral-800 transition-colors"
          aria-label={view === 'table' ? 'Показать Gantt' : 'Показать таблицу'}
        >
          <LayoutGrid size={14} />
          {view === 'table' ? 'Gantt' : 'Таблица'}
        </button>
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-3 sm:grid-cols-6 gap-2 sm:gap-4 mb-4">
        {Object.entries(STATUS_CONFIG).map(([key, config]) => (
          <button
            key={key}
            onClick={() => toggleStatus(key)}
            aria-pressed={filters.status === key}
            className={`p-4 rounded-xl border text-center transition-all duration-200 ${
              filters.status === key
                ? 'border-slate-400 dark:border-slate-500 bg-slate-100 dark:bg-neutral-800 ring-1 ring-slate-200 dark:ring-neutral-700'
                : 'bg-white dark:bg-neutral-900 border-neutral-100 dark:border-neutral-800 hover:border-neutral-200 dark:hover:border-neutral-700 hover:shadow-[0_1px_3px_rgba(0,0,0,0.04)]'
            }`}
          >
            <div className={`text-2xl font-semibold ${config.color} transition-transform duration-200 ${filters.status === key ? 'scale-105' : ''}`}>
              {statusCounts?.[key] ?? 0}
            </div>
            <div className="text-xs text-neutral-500 mt-1">{config.label}</div>
          </button>
        ))}
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 mb-6">
        <SearchInput
          onChange={(v) => updateFilter('search', v)}
          placeholder="Поиск по ID закупки, перевозчику..."
        />
        <div className="flex flex-wrap gap-3">
          <select
            value={filters.transporter || ''}
            onChange={(e) => updateFilter('transporter', e.target.value || undefined)}
            className="flex-1 sm:flex-none px-3 py-2 bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 text-slate-800 dark:text-slate-200 rounded-full text-sm focus:ring-2 focus:ring-slate-300 dark:focus:ring-slate-600 dark:[&>option]:bg-neutral-900 dark:[&>option]:text-slate-200"
            aria-label="Фильтр по перевозчику"
          >
            <option value="">Все перевозчики</option>
            {[...new Set(items.map((i) => i.transporter).filter(Boolean))].map((t) => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
          <input
            type="date"
            value={filters.date_from || ''}
            onChange={(e) => updateFilter('date_from', e.target.value || undefined)}
            className="px-3 py-2 bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 text-slate-800 dark:text-slate-200 rounded-full text-sm focus:ring-2 focus:ring-slate-300 dark:focus:ring-slate-600"
            placeholder="ETA от"
            aria-label="Дата отгрузки от"
          />
          <input
            type="date"
            value={filters.date_to || ''}
            onChange={(e) => updateFilter('date_to', e.target.value || undefined)}
            className="px-3 py-2 bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 text-slate-800 dark:text-slate-200 rounded-full text-sm focus:ring-2 focus:ring-slate-300 dark:focus:ring-slate-600"
            placeholder="ETA до"
            aria-label="Дата отгрузки до"
          />
        </div>
        <span className="text-xs text-neutral-400 sm:ml-auto">{total} записей</span>
      </div>

      {/* Delayed Alert */}
      {delayed.length > 0 && (
        <div className="mb-6">
          <Card className="p-5 border-amber-200 dark:border-amber-900/40 bg-amber-50/50 dark:bg-amber-950/20">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 bg-amber-100 dark:bg-amber-900/30 rounded-full flex items-center justify-center">
                <Clock className="w-4 h-4 text-amber-600 dark:text-amber-400" />
              </div>
              <div>
                <h2 className="text-sm font-semibold text-amber-800 dark:text-amber-300">
                  Задержки: {delayed.length} поставка(ок)
                </h2>
                <div className="mt-1 flex flex-wrap gap-2">
                  {delayed.slice(0, 5).map((d, i) => (
                    <span key={i} className="inline-flex items-center gap-1 px-2.5 py-0.5 bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400 rounded-full text-xs">
                      {d.purchase_id}: +{d.deviation_days} дн.
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </Card>
        </div>
      )}

      {/* Gantt View */}
      {view === 'gantt' && (
        <Card className="p-5 mb-6 overflow-x-auto">
          <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">Gantt — поставки</h3>
          {sorted.length === 0 ? (
            <p className="text-sm text-neutral-500">Нет данных для отображения</p>
          ) : (() => {
            const dates = sorted.flatMap((i) => [i.ship_date, i.eta_date].filter(Boolean)).map((d) => new Date(d!).getTime())
            const minDate = Math.min(...dates)
            const maxDate = Math.max(...dates)
            const range = maxDate - minDate || 1
            const barColors: Record<string, string> = {
              arrived: '#10b981', in_transit: '#f59e0b', delayed: '#ef4444',
              shipped: '#3b82f6', pending: '#94a3b8', cancelled: '#d1d5db',
            }
            return (
              <div className="space-y-1.5">
                {/* Timeline header */}
                <div className="flex items-center gap-2 mb-2 text-xs text-neutral-500">
                  <span className="w-[100px] shrink-0">ID</span>
                  <div className="flex-1 flex justify-between">
                    <span>{new Date(minDate).toLocaleDateString('ru')}</span>
                    <span>{new Date(maxDate).toLocaleDateString('ru')}</span>
                  </div>
                </div>
                {sorted.map((item) => {
                  const ship = item.ship_date ? new Date(item.ship_date).getTime() : minDate
                  const eta = item.eta_date ? new Date(item.eta_date).getTime() : maxDate
                  const left = ((ship - minDate) / range) * 100
                  const width = Math.max(((eta - ship) / range) * 100, 2)
                  const color = barColors[item.current_status] || '#94a3b8'
                  const isDelayed = item.current_status === 'delayed' || (item.deviation_days && item.deviation_days > 0)
                  return (
                    <div key={item.purchase_id} className="flex items-center gap-2 h-6">
                      <span className="w-[100px] shrink-0 text-xs font-medium text-slate-700 dark:text-slate-300 truncate">
                        {item.purchase_id}
                      </span>
                      <div className="flex-1 relative h-4 bg-neutral-100 dark:bg-neutral-800 rounded">
                        <div
                          className="absolute h-full rounded"
                          style={{
                            left: `${left}%`,
                            width: `${width}%`,
                            backgroundColor: color,
                            opacity: isDelayed ? 0.8 : 0.6,
                          }}
                          title={`${item.purchase_id}: ${item.ship_date || '?'} → ${item.eta_date || '?'} (${item.current_status})`}
                        />
                      </div>
                    </div>
                  )
                })}
              </div>
            )
          })()}
        </Card>
      )}

      {/* Table */}
      <Card className="overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <caption className="sr-only">Логистика поставок</caption>
            <thead>
              <tr className="border-b border-neutral-100 dark:border-neutral-800">
                {([
                  ['purchase_id', 'Закупка', 'text-left'],
                  ['ship_date', 'Дата отгрузки', 'text-left'],
                  ['eta_date', 'ETA', 'text-left'],
                  ['transporter', 'Перевозчик', 'text-left'],
                  ['current_status', 'Статус', 'text-center'],
                  ['deviation_days', 'Отклонение', 'text-right'],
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
              </tr>
            </thead>
            <tbody>
              {sorted.map((item) => {
                const status = STATUS_CONFIG[item.current_status] || STATUS_CONFIG.pending
                return (
                  <tr key={item.purchase_id} className="border-b border-neutral-50 dark:border-neutral-800/50 hover:bg-neutral-50 dark:hover:bg-neutral-800/30 transition-colors">
                    <td className="px-5 py-4">
                      <span className="font-medium text-slate-800 dark:text-slate-200">{item.purchase_id}</span>
                    </td>
                    <td className="px-5 py-4 text-neutral-600 dark:text-neutral-400">{item.ship_date || '—'}</td>
                    <td className="px-5 py-4 text-neutral-600 dark:text-neutral-400">{item.eta_date || '—'}</td>
                    <td className="px-5 py-4 text-neutral-600 dark:text-neutral-400">{item.transporter || '—'}</td>
                    <td className="px-5 py-4 text-center">
                      <Badge variant={status.variant}>{status.label}</Badge>
                    </td>
                    <td className="px-5 py-4 text-right">
                      {item.deviation_days ? (
                        <span className={`font-medium text-sm ${item.deviation_days > 0 ? 'text-red-500' : 'text-emerald-600'}`}>
                          {item.deviation_days > 0 ? '+' : ''}{item.deviation_days} дн.
                        </span>
                      ) : (
                        <span className="text-neutral-400">—</span>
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
            <Truck className="w-10 h-10 text-neutral-300 dark:text-neutral-600 mx-auto mb-3" />
            <p className="text-sm text-neutral-500">Нет данных о поставках</p>
          </div>
        )}
        <div className="px-5">
          <Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />
        </div>
      </Card>
    </div>
  )
}
