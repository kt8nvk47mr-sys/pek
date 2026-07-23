import { useState, useMemo } from 'react'
import { Truck, Clock, LayoutGrid } from 'lucide-react'
import type { LogisticsFilters } from '../api/types'
import ExportButton from '../components/ExportButton'
import Pagination from '../components/Pagination'
import { Card, Badge, PageHeader, FilterBar, DataTable, type Column } from '../components/ui'
import { useLogistics, useLogisticsCounts } from '../hooks'
import { PAGE_SIZE } from '../lib/constants'

const STATUS_CONFIG: Record<string, { label: string; variant: 'success' | 'warning' | 'error' | 'neutral' }> = {
  pending: { label: 'Ожидает', variant: 'neutral' },
  shipped: { label: 'Отгружен', variant: 'neutral' },
  in_transit: { label: 'В пути', variant: 'warning' },
  arrived: { label: 'Прибыл', variant: 'success' },
  delayed: { label: 'Задержан', variant: 'error' },
  cancelled: { label: 'Отменён', variant: 'neutral' },
}

export default function Logistics() {
  const [page, setPage] = useState(1)
  const [filters, setFilters] = useState<LogisticsFilters>({})
  const [sortKey, setSortKey] = useState<string>('eta_date')
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc')
  const [view, setView] = useState<'table' | 'gantt'>('table')

  const { data } = useLogistics(page, PAGE_SIZE, filters)
  const { data: statusCounts } = useLogisticsCounts()
  const items = data?.items ?? []
  const total = data?.total ?? 0

  const handleSort = (key: string) => {
    if (sortKey === key) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortKey(key)
      setSortDir('asc')
    }
  }

  const sorted = useMemo(() => {
    return [...items].sort((a, b) => {
      const av: unknown = a[sortKey as keyof typeof a]
      const bv: unknown = b[sortKey as keyof typeof b]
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

  const columns: Column<Record<string, unknown>>[] = [
    {
      key: 'purchase_id',
      label: 'Закупка',
      sortable: true,
      render: (item) => <span className="font-medium text-zinc-800 dark:text-zinc-200">{String(item.purchase_id)}</span>,
    },
    {
      key: 'ship_date',
      label: 'Дата отгрузки',
      sortable: true,
      render: (item) => <span className="text-zinc-600 dark:text-zinc-400">{String(item.ship_date || '—')}</span>,
    },
    {
      key: 'eta_date',
      label: 'ETA',
      sortable: true,
      render: (item) => <span className="text-zinc-600 dark:text-zinc-400">{String(item.eta_date || '—')}</span>,
    },
    {
      key: 'transporter',
      label: 'Перевозчик',
      render: (item) => <span className="text-zinc-600 dark:text-zinc-400">{String(item.transporter || '—')}</span>,
    },
    {
      key: 'current_status',
      label: 'Статус',
      align: 'center',
      render: (item) => {
        const status = STATUS_CONFIG[String(item.current_status)] || STATUS_CONFIG.pending
        return <Badge variant={status.variant}>{status.label}</Badge>
      },
    },
    {
      key: 'deviation_days',
      label: 'Отклонение',
      align: 'right',
      sortable: true,
      render: (item) => {
        const days = Number(item.deviation_days)
        if (!days) return <span className="text-zinc-400">—</span>
        return (
          <span className={`font-medium text-sm ${days > 0 ? 'text-red-500' : 'text-emerald-600'}`}>
            {days > 0 ? '+' : ''}{days} дн.
          </span>
        )
      },
    },
  ]

  return (
    <div className="p-6 sm:p-8">
      <PageHeader
        title="Логистика"
        description="Трекинг поставок пека и нефтяного кокса"
        action={
          <div className="flex items-center gap-2">
            <ExportButton table="logistics" params={exportParams} />
            <button
              onClick={() => setView(view === 'table' ? 'gantt' : 'table')}
              className="flex items-center gap-1.5 px-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 hover:bg-zinc-50 dark:hover:bg-zinc-800 transition-colors"
            >
              <LayoutGrid size={14} />
              {view === 'table' ? 'Gantt' : 'Таблица'}
            </button>
          </div>
        }
      />

      {/* Status Cards */}
      <div className="grid grid-cols-3 sm:grid-cols-6 gap-2 sm:gap-4 mb-4">
        {Object.entries(STATUS_CONFIG).map(([key, config]) => (
          <button
            key={key}
            onClick={() => toggleStatus(key)}
            aria-pressed={filters.status === key}
            className={`p-4 rounded-xl border text-center transition-all duration-200 ${
              filters.status === key
                ? 'border-zinc-400 dark:border-zinc-500 bg-zinc-100 dark:bg-zinc-800 ring-1 ring-zinc-200 dark:ring-zinc-700'
                : 'bg-white dark:bg-zinc-900 border-zinc-100 dark:border-zinc-800 hover:border-zinc-200 dark:hover:border-zinc-700'
            }`}
          >
            <div className="text-2xl font-semibold text-zinc-800 dark:text-zinc-200">
              {statusCounts?.[key] ?? 0}
            </div>
            <div className="text-xs text-zinc-500 mt-1">{config.label}</div>
          </button>
        ))}
      </div>

      <FilterBar
        searchPlaceholder="Поиск по ID закупки, перевозчику..."
        onSearchChange={(v) => updateFilter('search', v)}
        filters={[
          {
            key: 'transporter',
            label: 'Все перевозчики',
            options: [...new Set(items.map((i) => i.transporter).filter(Boolean))].map((t) => ({ value: t!, label: t! })),
            value: filters.transporter || '',
            onChange: (v) => updateFilter('transporter', v || undefined),
          },
        ]}
        count={total}
      />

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

      <Card className="overflow-hidden">
        <DataTable
          columns={columns}
          data={sorted as unknown as Record<string, unknown>[]}
          sortKey={sortKey}
          sortDir={sortDir}
          onSort={handleSort}
          emptyMessage="Нет данных о поставках"
          emptyIcon={<Truck className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
          footer={<Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />}
        />
      </Card>
    </div>
  )
}
