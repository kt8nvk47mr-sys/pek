import { useEffect, useState, useCallback } from 'react'
import { getLogistics } from '../api/client'
import type { LogisticsFilters } from '../api/client'
import ExportButton from './ExportButton'
import Pagination from './Pagination'
import SearchInput from './SearchInput'
import type { LogisticsItem } from '../types'

const STATUS_CONFIG: Record<string, { label: string; color: string; bg: string }> = {
  pending: { label: 'Ожидает', color: 'text-slate-600', bg: 'bg-slate-100' },
  shipped: { label: 'Отгружен', color: 'text-blue-600', bg: 'bg-blue-100' },
  in_transit: { label: 'В пути', color: 'text-amber-600', bg: 'bg-amber-100' },
  arrived: { label: 'Прибыл', color: 'text-emerald-600', bg: 'bg-emerald-100' },
  delayed: { label: 'Задержан', color: 'text-red-600', bg: 'bg-red-100' },
  cancelled: { label: 'Отменён', color: 'text-slate-500', bg: 'bg-slate-100' },
}

const PAGE_SIZE = 20

export default function Logistics() {
  const [items, setItems] = useState<LogisticsItem[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [filters, setFilters] = useState<LogisticsFilters>({})

  const fetchData = useCallback(() => {
    getLogistics(page, PAGE_SIZE, filters).then((res) => {
      setItems(res.items)
      setTotal(res.total)
    })
  }, [page, filters])

  useEffect(() => { fetchData() }, [fetchData])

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
    <div className="p-4 sm:p-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 sm:mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 dark:text-slate-100">Логистика</h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">Трекинг поставок пека и нефтяного кокса</p>
        </div>
        <ExportButton table="logistics" params={exportParams} />
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-3 sm:grid-cols-6 gap-2 sm:gap-4 mb-4">
        {Object.entries(STATUS_CONFIG).map(([key, config]) => (
          <button
            key={key}
            onClick={() => toggleStatus(key)}
            className={`p-4 rounded-2xl border text-center transition-all ${
              filters.status === key
                ? 'border-blue-300 dark:border-blue-600 bg-blue-50 dark:bg-blue-900/30 ring-2 ring-blue-100 dark:ring-blue-800/50'
                : 'bg-white dark:bg-slate-800 border-slate-100 dark:border-slate-700 hover:border-slate-200 dark:hover:border-slate-600'
            }`}
          >
            <div className={`text-3xl font-bold ${config.color}`}>
              {items.filter(i => i.current_status === key).length}
            </div>
            <div className="text-sm text-slate-500 dark:text-slate-400 mt-1">{config.label}</div>
          </button>
        ))}
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 mb-6">
        <SearchInput
          value={filters.search || ''}
          onChange={(v) => updateFilter('search', v)}
          placeholder="Поиск по ID закупки, перевозчику..."
        />
        <div className="flex flex-wrap gap-3">
          <select
            value={filters.transporter || ''}
            onChange={(e) => updateFilter('transporter', e.target.value || undefined)}
            className="flex-1 sm:flex-none px-3 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-600 text-slate-800 dark:text-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500"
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
            className="px-3 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-600 text-slate-800 dark:text-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500"
            placeholder="ETA от"
          />
          <input
            type="date"
            value={filters.date_to || ''}
            onChange={(e) => updateFilter('date_to', e.target.value || undefined)}
            className="px-3 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-600 text-slate-800 dark:text-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500"
          placeholder="ETA до"
          />
        </div>
        <span className="text-xs text-slate-400 dark:text-slate-500 sm:ml-auto">{total} записей</span>
      </div>

      {/* Delayed Alert */}
      {delayed.length > 0 && (
        <div className="bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-200 rounded-2xl p-5 mb-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-amber-100 rounded-xl flex items-center justify-center">
              <span className="text-xl">⏰</span>
            </div>
            <div>
              <h2 className="text-base font-semibold text-amber-800">
                Задержки: {delayed.length} поставка(ок)
              </h2>
              <div className="mt-1 flex flex-wrap gap-2">
                {delayed.slice(0, 5).map((d, i) => (
                  <span key={i} className="inline-flex items-center gap-1 px-3 py-1 bg-amber-100 text-amber-700 rounded-full text-sm">
                    {d.purchase_id}: +{d.deviation_days} дн.
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Table */}
      <div className="bg-white dark:bg-slate-800 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-slate-50 dark:bg-slate-700/50 border-b border-slate-200 dark:border-slate-600">
                <th className="px-5 py-4 text-left text-sm font-semibold text-slate-600 dark:text-slate-300">Закупка</th>
                <th className="px-5 py-4 text-left text-sm font-semibold text-slate-600 dark:text-slate-300">Дата отгрузки</th>
                <th className="px-5 py-4 text-left text-sm font-semibold text-slate-600 dark:text-slate-300">ETA</th>
                <th className="px-5 py-4 text-left text-sm font-semibold text-slate-600 dark:text-slate-300">Перевозчик</th>
                <th className="px-5 py-4 text-center text-sm font-semibold text-slate-600 dark:text-slate-300">Статус</th>
                <th className="px-5 py-4 text-right text-sm font-semibold text-slate-600 dark:text-slate-300">Отклонение</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
              {items.map((item, i) => {
                const status = STATUS_CONFIG[item.current_status] || STATUS_CONFIG.pending
                return (
                  <tr key={i} className="hover:bg-slate-50 dark:hover:bg-slate-700/50 transition-colors">
                    <td className="px-5 py-4">
                      <span className="font-medium text-slate-800 dark:text-slate-200">{item.purchase_id}</span>
                    </td>
                    <td className="px-5 py-4 text-slate-600 dark:text-slate-400">{item.ship_date || '—'}</td>
                    <td className="px-5 py-4 text-slate-600 dark:text-slate-400">{item.eta_date || '—'}</td>
                    <td className="px-5 py-4 text-slate-600 dark:text-slate-400">{item.transporter || '—'}</td>
                    <td className="px-5 py-4 text-center">
                      <span className={`inline-flex px-3 py-1 rounded-full text-xs font-semibold ${status.bg} ${status.color}`}>
                        {status.label}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-right">
                      {item.deviation_days ? (
                        <span className={`font-semibold ${item.deviation_days > 0 ? 'text-red-600' : 'text-emerald-600'}`}>
                          {item.deviation_days > 0 ? '+' : ''}{item.deviation_days} дн.
                        </span>
                      ) : (
                        <span className="text-slate-400">—</span>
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
            <div className="text-4xl mb-3">🚚</div>
            <p className="text-slate-500 dark:text-slate-400">Нет данных о поставках</p>
          </div>
        )}
        <div className="px-5">
          <Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />
        </div>
      </div>
    </div>
  )
}
