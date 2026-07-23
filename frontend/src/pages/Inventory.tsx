import { useState, useMemo } from 'react'
import { Package, AlertTriangle } from 'lucide-react'
import type { InventoryFilters } from '../api/types'
import ExportButton from '../components/ExportButton'
import Pagination from '../components/Pagination'
import { Card, Badge, PageHeader, FilterBar, DataTable, type Column } from '../components/ui'
import { useInventory } from '../hooks'
import { PAGE_SIZE } from '../lib/constants'

export default function Inventory() {
  const [page, setPage] = useState(1)
  const [filters, setFilters] = useState<InventoryFilters>({})
  const [sortKey, setSortKey] = useState<string>('plant')
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc')

  const { data } = useInventory(page, PAGE_SIZE, filters)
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

  const updateFilter = <K extends keyof InventoryFilters>(key: K, value: InventoryFilters[K]) => {
    setFilters((prev) => ({ ...prev, [key]: value || undefined }))
    setPage(1)
  }

  const exportParams: Record<string, string> = {}
  if (filters.material_type) exportParams.material_type = filters.material_type
  if (filters.plant) exportParams.plant = filters.plant

  const alerts = items.filter((i) => i.volume_tons < i.min_safety_stock_tons)
  const plants = [...new Set(items.map((i) => i.plant))]

  const columns: Column<Record<string, unknown>>[] = [
    {
      key: 'plant',
      label: 'Площадка',
      sortable: true,
      render: (item) => <span className="font-medium text-zinc-800 dark:text-zinc-200">{String(item.plant)}</span>,
    },
    {
      key: 'warehouse',
      label: 'Склад',
      render: (item) => <span className="text-zinc-600 dark:text-zinc-400">{String(item.warehouse)}</span>,
    },
    {
      key: 'material_type',
      label: 'Материал',
      render: (item) => (
        <Badge variant={item.material_type === 'pitch' ? 'warning' : 'neutral'}>
          {item.material_type === 'pitch' ? 'Пек' : 'Кокс'}
        </Badge>
      ),
    },
    {
      key: 'material_grade',
      label: 'Марка',
      render: (item) => <span className="text-zinc-600 dark:text-zinc-400">{String(item.material_grade)}</span>,
    },
    {
      key: 'volume_tons',
      label: 'Остаток (т)',
      align: 'right',
      sortable: true,
      render: (item) => <span className="font-medium text-zinc-800 dark:text-zinc-200">{Number(item.volume_tons).toLocaleString()}</span>,
    },
    {
      key: 'min_safety_stock_tons',
      label: 'Safety Stock',
      align: 'right',
      render: (item) => <span className="text-zinc-500">{Number(item.min_safety_stock_tons).toLocaleString()}</span>,
    },
    {
      key: 'days_of_stock',
      label: 'Дней запаса',
      align: 'right',
      sortable: true,
      render: (item) => (
        <span className={`font-medium ${Number(item.days_of_stock) < 5 ? 'text-amber-600 dark:text-amber-400' : 'text-zinc-800 dark:text-zinc-200'}`}>
          {Number(item.days_of_stock).toFixed(1)}
        </span>
      ),
    },
    {
      key: 'status',
      label: 'Статус',
      align: 'center',
      render: (item) => {
        const isLow = Number(item.volume_tons) < Number(item.min_safety_stock_tons)
        return isLow ? <Badge variant="error">НИЗКИЙ</Badge> : <Badge variant="success">Норма</Badge>
      },
    },
  ]

  return (
    <div className="p-6 sm:p-8">
      <PageHeader
        title="Остатки на складах"
        description="Текущие запасы пека и нефтяного кокса"
        action={<ExportButton table="inventory" params={exportParams} />}
      />

      <FilterBar
        searchPlaceholder="Поиск по площадке, складу, марке..."
        onSearchChange={(v) => updateFilter('search', v)}
        filters={[
          {
            key: 'material_type',
            label: 'Все материалы',
            options: [
              { value: 'pitch', label: 'Пек' },
              { value: 'coke', label: 'Кокс' },
            ],
            value: filters.material_type || '',
            onChange: (v) => updateFilter('material_type', v || undefined),
          },
          {
            key: 'plant',
            label: 'Все площадки',
            options: plants.map((p) => ({ value: p, label: p })),
            value: filters.plant || '',
            onChange: (v) => updateFilter('plant', v || undefined),
          },
        ]}
        count={total}
      />

      {alerts.length > 0 && (
        <div className="mb-6">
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

      <Card className="overflow-hidden">
        <DataTable
          columns={columns}
          data={sorted as unknown as Record<string, unknown>[]}
          sortKey={sortKey}
          sortDir={sortDir}
          onSort={handleSort}
          emptyMessage="Нет данных об остатках"
          emptyIcon={<Package className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
          footer={<Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />}
        />
      </Card>
    </div>
  )
}
