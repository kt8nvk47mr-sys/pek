import { useEffect, useState, useCallback } from 'react'
import { getInventory } from '../api/client'
import type { InventoryFilters } from '../api/client'
import ExportButton from './ExportButton'
import Pagination from './Pagination'
import SearchInput from './SearchInput'
import type { InventoryItem } from '../types'

const PAGE_SIZE = 20

export default function Inventory() {
  const [items, setItems] = useState<InventoryItem[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [filters, setFilters] = useState<InventoryFilters>({})

  const fetchData = useCallback(() => {
    getInventory(page, PAGE_SIZE, filters).then((res) => {
      setItems(res.items)
      setTotal(res.total)
    })
  }, [page, filters])

  useEffect(() => { fetchData() }, [fetchData])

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
    <div className="p-4 sm:p-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 sm:mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 dark:text-slate-100">Остатки на складах</h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">Текущие запасы пека и нефтяного кокса</p>
        </div>
        <ExportButton table="inventory" params={exportParams} />
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 mb-6">
        <SearchInput
          value={filters.search || ''}
          onChange={(v) => updateFilter('search', v)}
          placeholder="Поиск по площадке, складу, марке..."
        />
        <div className="flex gap-3">
          <select
            value={filters.material_type || ''}
            onChange={(e) => updateFilter('material_type', e.target.value || undefined)}
            className="flex-1 sm:flex-none px-3 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-600 text-slate-800 dark:text-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Все материалы</option>
            <option value="pitch">Пек</option>
            <option value="coke">Кокс</option>
          </select>
          <select
            value={filters.plant || ''}
            onChange={(e) => updateFilter('plant', e.target.value || undefined)}
            className="flex-1 sm:flex-none px-3 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-600 text-slate-800 dark:text-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Все площадки</option>
            {plants.map((p) => (
              <option key={p} value={p}>{p}</option>
            ))}
          </select>
        </div>
        <span className="text-xs text-slate-400 dark:text-slate-500 sm:ml-auto">{total} записей</span>
      </div>

      {/* Alerts */}
      {alerts.length > 0 && (
        <div className="bg-gradient-to-r from-red-50 to-orange-50 border border-red-200 rounded-2xl p-5 mb-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-red-100 rounded-xl flex items-center justify-center">
              <span className="text-xl">⚠️</span>
            </div>
            <div>
              <h2 className="text-base font-semibold text-red-800">
                Внимание: {alerts.length} склад(ов) ниже уровня безопасности
              </h2>
              <div className="mt-1 space-y-1">
                {alerts.map((a, i) => (
                  <p key={i} className="text-sm text-red-600">
                    {a.plant} / {a.warehouse}: {a.volume_tons} т (мин. {a.min_safety_stock_tons} т)
                  </p>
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
                <th className="px-5 py-4 text-left text-sm font-semibold text-slate-600 dark:text-slate-300">Площадка</th>
                <th className="px-5 py-4 text-left text-sm font-semibold text-slate-600 dark:text-slate-300">Склад</th>
                <th className="px-5 py-4 text-left text-sm font-semibold text-slate-600 dark:text-slate-300">Материал</th>
                <th className="px-5 py-4 text-left text-sm font-semibold text-slate-600 dark:text-slate-300">Марка</th>
                <th className="px-5 py-4 text-right text-sm font-semibold text-slate-600 dark:text-slate-300">Остаток (т)</th>
                <th className="px-5 py-4 text-right text-sm font-semibold text-slate-600 dark:text-slate-300">Safety Stock</th>
                <th className="px-5 py-4 text-right text-sm font-semibold text-slate-600 dark:text-slate-300">Дней запаса</th>
                <th className="px-5 py-4 text-center text-sm font-semibold text-slate-600 dark:text-slate-300">Статус</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
              {items.map((item, i) => {
                const isLow = item.volume_tons < item.min_safety_stock_tons
                return (
                  <tr key={i} className={`hover:bg-slate-50 dark:hover:bg-slate-700/50 transition-colors ${isLow ? 'bg-red-50 dark:bg-red-900/20' : ''}`}>
                    <td className="px-5 py-4">
                      <span className="font-medium text-slate-800 dark:text-slate-200">{item.plant}</span>
                    </td>
                    <td className="px-5 py-4 text-slate-600 dark:text-slate-400">{item.warehouse}</td>
                    <td className="px-5 py-4">
                      <span className={`inline-flex px-3 py-1 rounded-full text-xs font-medium ${
                        item.material_type === 'pitch'
                          ? 'bg-amber-100 text-amber-700'
                          : 'bg-slate-100 text-slate-700'
                      }`}>
                        {item.material_type === 'pitch' ? 'Пек' : 'Кокс'}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-slate-600 dark:text-slate-400">{item.material_grade}</td>
                    <td className="px-5 py-4 text-right font-semibold text-slate-800 dark:text-slate-200">
                      {item.volume_tons.toLocaleString()}
                    </td>
                    <td className="px-5 py-4 text-right text-slate-500 dark:text-slate-400">
                      {item.min_safety_stock_tons?.toLocaleString()}
                    </td>
                    <td className="px-5 py-4 text-right">
                      <span className={`font-medium ${item.days_of_stock < 5 ? 'text-amber-600 dark:text-amber-400' : 'text-slate-800 dark:text-slate-200'}`}>
                        {item.days_of_stock?.toFixed(1)}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-center">
                      {isLow ? (
                        <span className="inline-flex px-3 py-1 bg-red-100 text-red-700 rounded-full text-xs font-semibold">
                          НИЗКИЙ
                        </span>
                      ) : (
                        <span className="inline-flex px-3 py-1 bg-emerald-100 text-emerald-700 rounded-full text-xs font-semibold">
                          Норма
                        </span>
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
            <div className="text-4xl mb-3">📦</div>
            <p className="text-slate-500 dark:text-slate-400">Нет данных об остатках</p>
          </div>
        )}
        <div className="px-5">
          <Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />
        </div>
      </div>
    </div>
  )
}
