import { Truck, AlertTriangle, Package } from 'lucide-react'
import { Card, Badge, PageHeader, DataTable, type Column } from '../components/ui'
import ErrorState from '../components/shared/ErrorState'
import { useZakupshchikDashboard } from '../hooks'

export default function DashboardZakupshchik() {
  const { data, isLoading, isError } = useZakupshchikDashboard()

  if (isError) {
    return (
      <div className="p-4 sm:p-8">
        <ErrorState message="Не удалось загрузить дашборд закупщика" />
      </div>
    )
  }

  const inTransit = data?.in_transit ?? []
  const overdue = data?.overdue ?? []
  const inventory = data?.inventory ?? []
  const lowStock = inventory.filter(
    (i) => i.volume_tons < i.min_safety_stock_tons
  )

  const transitColumns: Column<Record<string, unknown>>[] = [
    {
      key: 'purchase_id',
      label: 'Закупка',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {String(item.purchase_id)}
        </span>
      ),
    },
    {
      key: 'supplier_name',
      label: 'Поставщик',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.supplier_name ?? '—')}
        </span>
      ),
    },
    {
      key: 'transporter',
      label: 'Перевозчик',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.transporter)}
        </span>
      ),
    },
    {
      key: 'ship_date',
      label: 'Отгрузка',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.ship_date)}
        </span>
      ),
    },
    {
      key: 'eta_date',
      label: 'ETA',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.eta_date)}
        </span>
      ),
    },
    {
      key: 'deviation_days',
      label: 'Отклонение',
      align: 'center',
      render: (item) => {
        const days = Number(item.deviation_days)
        if (days > 0) return <Badge variant="error">+{days} дн.</Badge>
        if (days < 0) return <Badge variant="success">{days} дн.</Badge>
        return <Badge variant="neutral">0 дн.</Badge>
      },
    },
  ]

  const overdueColumns: Column<Record<string, unknown>>[] = [
    {
      key: 'purchase_id',
      label: 'Закупка',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {String(item.purchase_id)}
        </span>
      ),
    },
    {
      key: 'supplier_name',
      label: 'Поставщик',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.supplier_name ?? '—')}
        </span>
      ),
    },
    {
      key: 'current_status',
      label: 'Статус',
      render: (item) => <Badge variant="error">{String(item.current_status)}</Badge>,
    },
    {
      key: 'deviation_days',
      label: 'Дней опоздания',
      align: 'center',
      render: (item) => (
        <span className="font-semibold text-red-600 dark:text-red-400">
          +{Number(item.deviation_days)}
        </span>
      ),
    },
    {
      key: 'deviation_reason',
      label: 'Причина',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.deviation_reason ?? '—')}
        </span>
      ),
    },
  ]

  const inventoryColumns: Column<Record<string, unknown>>[] = [
    {
      key: 'plant',
      label: 'Площадка',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {String(item.plant)}
        </span>
      ),
    },
    {
      key: 'warehouse',
      label: 'Склад',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.warehouse)}
        </span>
      ),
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
      key: 'volume_tons',
      label: 'Остаток (т)',
      align: 'right',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {Number(item.volume_tons).toLocaleString()}
        </span>
      ),
    },
    {
      key: 'min_safety_stock_tons',
      label: 'Safety Stock',
      align: 'right',
      render: (item) => (
        <span className="text-zinc-500">
          {Number(item.min_safety_stock_tons).toLocaleString()}
        </span>
      ),
    },
    {
      key: 'days_of_stock',
      label: 'Дней запаса',
      align: 'right',
      render: (item) => {
        const days = Number(item.days_of_stock)
        const isLow = days < 5
        return (
          <span className={`font-medium ${isLow ? 'text-amber-600 dark:text-amber-400' : 'text-zinc-800 dark:text-zinc-200'}`}>
            {days.toFixed(1)}
          </span>
        )
      },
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
    <div className="p-4 sm:p-8">
      <PageHeader
        title="Панель закупщика"
        description="Оперативный мониторинг поставок, опозданий и остатков"
      />

      {/* Low stock alert */}
      {lowStock.length > 0 && (
        <div className="mb-6">
          <Card className="p-5 border-red-200 dark:border-red-900/40 bg-red-50/50 dark:bg-red-950/20">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 bg-red-100 dark:bg-red-900/30 rounded-full flex items-center justify-center">
                <AlertTriangle className="w-4 h-4 text-red-600 dark:text-red-400" />
              </div>
              <div>
                <h2 className="text-sm font-semibold text-red-800 dark:text-red-300">
                  Внимание: {lowStock.length} склад(ов) ниже уровня безопасности
                </h2>
                <div className="mt-1 space-y-1">
                  {lowStock.map((s, i) => (
                    <p key={i} className="text-xs text-red-600 dark:text-red-400">
                      {s.plant} / {s.warehouse}: {s.volume_tons} т (мин. {s.min_safety_stock_tons} т)
                    </p>
                  ))}
                </div>
              </div>
            </div>
          </Card>
        </div>
      )}

      {/* KPI summary */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-blue-500" />
            <Truck className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-neutral-900 dark:text-neutral-50">
            {isLoading ? '—' : inTransit.length}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            В пути
          </p>
        </div>

        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-red-500" />
            <AlertTriangle className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-red-600 dark:text-red-400">
            {isLoading ? '—' : overdue.length}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            Опоздания
          </p>
        </div>

        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-emerald-500" />
            <Package className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-neutral-900 dark:text-neutral-50">
            {isLoading ? '—' : inventory.length}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            Позиций на складах
          </p>
        </div>

        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-amber-500" />
            <AlertTriangle className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-amber-600 dark:text-amber-400">
            {isLoading ? '—' : lowStock.length}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            Ниже Safety Stock
          </p>
        </div>
      </div>

      {/* Sections */}
      <div className="space-y-8">
        {/* In Transit */}
        <section>
          <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-50 mb-4">
            Текущие поставки в пути
          </h2>
          <Card className="overflow-hidden">
            <DataTable
              columns={transitColumns}
              data={inTransit as unknown as Record<string, unknown>[]}
              emptyMessage="Нет поставок в пути"
              emptyIcon={<Truck className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
            />
          </Card>
        </section>

        {/* Overdue */}
        <section>
          <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-50 mb-4">
            Опоздавшие поставки
          </h2>
          <Card className="overflow-hidden">
            <DataTable
              columns={overdueColumns}
              data={overdue as unknown as Record<string, unknown>[]}
              emptyMessage="Нет опоздавших поставок"
              emptyIcon={<AlertTriangle className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
            />
          </Card>
        </section>

        {/* Inventory */}
        <section>
          <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-50 mb-4">
            Остатки на складах
          </h2>
          <Card className="overflow-hidden">
            <DataTable
              columns={inventoryColumns}
              data={inventory as unknown as Record<string, unknown>[]}
              emptyMessage="Нет данных об остатках"
              emptyIcon={<Package className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
            />
          </Card>
        </section>
      </div>
    </div>
  )
}
