import { useState, useMemo } from 'react'
import { Globe } from 'lucide-react'
import { Card, Badge, PageHeader, DataTable, type Column } from '../components/ui'
import ErrorState from '../components/shared/ErrorState'
import Pagination from '../components/Pagination'
import { useGlobalFlows } from '../hooks'
import { PAGE_SIZE } from '../lib/constants'

const MATERIAL_LABELS: Record<string, string> = {
  pitch: 'Пек',
  petcoke: 'Нефтяной кокс',
}

export default function WorldMap() {
  const [filter, setFilter] = useState<'all' | 'pitch' | 'petcoke'>('all')
  const [page, setPage] = useState(1)
  const { data, isLoading: loading, isError } = useGlobalFlows()
  const flows = data?.flows ?? []

  const filtered = useMemo(
    () => (filter === 'all' ? flows : flows.filter((f) => f.material === filter)),
    [flows, filter],
  )

  const total = filtered.length
  const paged = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)

  const totalByMaterial = useMemo(
    () =>
      flows.reduce((acc, f) => {
        acc[f.material] = (acc[f.material] || 0) + f.volume_tons
        return acc
      }, {} as Record<string, number>),
    [flows],
  )

  const totalVolume = useMemo(() => filtered.reduce((s, f) => s + f.volume_tons, 0), [filtered])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96 text-zinc-500">
        <Globe className="w-5 h-5 mr-2 animate-pulse" />
        Загрузка...
      </div>
    )
  }

  if (isError) {
    return (
      <div className="p-6 sm:p-8">
        <PageHeader title="Мировые потоки" description="Торговые маршруты пека и нефтяного кокса" />
        <ErrorState message="Не удалось загрузить данные о торговых потоках" />
      </div>
    )
  }

  const columns: Column<Record<string, unknown>>[] = [
    {
      key: 'source_country',
      label: 'Откуда',
      render: (item) => <span className="font-medium text-zinc-800 dark:text-zinc-200">{String(item.source_country)}</span>,
    },
    {
      key: 'dest_country',
      label: 'Куда',
      render: (item) => <span className="text-zinc-600 dark:text-zinc-400">{String(item.dest_country)}</span>,
    },
    {
      key: 'material',
      label: 'Материал',
      render: (item) => (
        <Badge variant={item.material === 'pitch' ? 'neutral' : 'warning'}>
          {MATERIAL_LABELS[String(item.material)]}
        </Badge>
      ),
    },
    {
      key: 'volume_tons',
      label: 'Объём, т',
      align: 'right',
      render: (item) => <span className="font-medium text-zinc-800 dark:text-zinc-200">{Number(item.volume_tons).toLocaleString()}</span>,
    },
    {
      key: 'percentage',
      label: '% от общего',
      align: 'right',
      render: (item) => {
        const pct = totalVolume > 0 ? (Number(item.volume_tons) / totalVolume * 100).toFixed(1) : '0.0'
        return <span className="text-zinc-500">{pct}%</span>
      },
    },
  ]

  return (
    <div className="p-6 sm:p-8 space-y-6">
      <PageHeader
        title="Мировые потоки"
        description="Торговые маршруты пека и нефтяного кокса"
      />

      <div className="flex gap-2">
        {(['all', 'pitch', 'petcoke'] as const).map((m) => (
          <button
            key={m}
            onClick={() => setFilter(m)}
            aria-pressed={filter === m}
            className={`px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 ${
              filter === m
                ? 'bg-zinc-800 dark:bg-zinc-200 text-white dark:text-zinc-800'
                : 'bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-700 text-zinc-600 dark:text-zinc-400 hover:border-zinc-300 dark:hover:border-zinc-600'
            }`}
          >
            {m === 'all' ? 'Все' : MATERIAL_LABELS[m]}
            {m !== 'all' && totalByMaterial[m] && (
              <span className="ml-2 opacity-75">
                {(totalByMaterial[m] / 1000).toFixed(0)}K т
              </span>
            )}
          </button>
        ))}
      </div>

      <Card className="overflow-hidden">
        <DataTable
          columns={columns}
          data={paged as unknown as Record<string, unknown>[]}
          emptyMessage="Нет данных о торговых потоках"
          emptyIcon={<Globe className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
          footer={<Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />}
        />
      </Card>
    </div>
  )
}
