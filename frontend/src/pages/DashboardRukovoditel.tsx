import { AlertTriangle, FileText, ShieldAlert } from 'lucide-react'
import { Card, Badge, PageHeader, DataTable, type Column } from '../components/ui'
import ErrorState from '../components/shared/ErrorState'
import { useRukovoditelDashboard } from '../hooks'

export default function DashboardRukovoditel() {
  const { data, isLoading, isError } = useRukovoditelDashboard()

  if (isError) {
    return (
      <div className="p-4 sm:p-8">
        <ErrorState message="Не удалось загрузить дашборд руководителя" />
      </div>
    )
  }

  const budget = data?.budget ?? []
  const contracts = data?.upcoming_contracts ?? []
  const riskSummary = data?.risk_summary ?? []

  const budgetColumns: Column<Record<string, unknown>>[] = [
    {
      key: 'material_category',
      label: 'Категория',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {String(item.material_category)}
        </span>
      ),
    },
    {
      key: 'planned',
      label: 'План (₽)',
      align: 'right',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {Number(item.planned).toLocaleString()}
        </span>
      ),
    },
    {
      key: 'planned_volume',
      label: 'План (т)',
      align: 'right',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {Number(item.planned_volume).toLocaleString()}
        </span>
      ),
    },
  ]

  const contractColumns: Column<Record<string, unknown>>[] = [
    {
      key: 'contract_id',
      label: 'Договор',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {String(item.contract_id)}
        </span>
      ),
    },
    {
      key: 'supplier_name',
      label: 'Поставщик',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.supplier_name)}
        </span>
      ),
    },
    {
      key: 'date_end',
      label: 'Окончание',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {String(item.date_end)}
        </span>
      ),
    },
    {
      key: 'volume_tons',
      label: 'Объём (т)',
      align: 'right',
      render: (item) => (
        <span className="text-zinc-600 dark:text-zinc-400">
          {Number(item.volume_tons).toLocaleString()}
        </span>
      ),
    },
    {
      key: 'status',
      label: 'Статус',
      align: 'center',
      render: (item) => <Badge variant="neutral">{String(item.status)}</Badge>,
    },
  ]

  const riskColumns: Column<Record<string, unknown>>[] = [
    {
      key: 'name',
      label: 'Поставщик',
      render: (item) => (
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {String(item.name)}
        </span>
      ),
    },
    {
      key: 'delays',
      label: 'Опозданий',
      align: 'center',
      render: (item) => (
        <span className="font-semibold text-red-600 dark:text-red-400">
          {Number(item.delays)}
        </span>
      ),
    },
  ]

  return (
    <div className="p-4 sm:p-8">
      <PageHeader
        title="Панель руководителя"
        description="Бюджет, сроки договоров и риски поставщиков"
      />

      {/* Summary cards */}
      <div className="grid grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-blue-500" />
            <FileText className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-neutral-900 dark:text-neutral-50">
            {isLoading ? '—' : budget.length}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            Категорий бюджета
          </p>
        </div>

        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-amber-500" />
            <FileText className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-amber-600 dark:text-amber-400">
            {isLoading ? '—' : contracts.length}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            Договоров истекает (90 дн.)
          </p>
        </div>

        <div className="rounded-xl border bg-white p-5 shadow-luxury dark:bg-neutral-900 dark:border-neutral-800">
          <div className="flex items-start justify-between mb-3">
            <div className="w-2 h-2 rounded-full bg-red-500" />
            <ShieldAlert className="h-4 w-4 text-neutral-400 dark:text-neutral-600" strokeWidth={1.5} />
          </div>
          <p className="text-2xl font-bold tracking-tight text-red-600 dark:text-red-400">
            {isLoading ? '—' : riskSummary.length}
          </p>
          <p className="mt-1 text-xs font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400">
            Поставщиков с задержками
          </p>
        </div>
      </div>

      <div className="space-y-8">
        {/* Budget utilization */}
        <section>
          <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-50 mb-4">
            Бюджет по категориям
          </h2>
          <Card className="overflow-hidden">
            <DataTable
              columns={budgetColumns}
              data={budget as unknown as Record<string, unknown>[]}
              emptyMessage="Нет данных о бюджете"
              emptyIcon={<AlertTriangle className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
            />
          </Card>
        </section>

        {/* Upcoming contracts */}
        <section>
          <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-50 mb-4">
            Истекающие договоры (ближайшие 90 дней)
          </h2>
          <Card className="overflow-hidden">
            <DataTable
              columns={contractColumns}
              data={contracts as unknown as Record<string, unknown>[]}
              emptyMessage="Нет истекающих договоров"
              emptyIcon={<FileText className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
            />
          </Card>
        </section>

        {/* Risk summary */}
        <section>
          <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-50 mb-4">
            Риски поставщиков
          </h2>
          <Card className="overflow-hidden">
            <DataTable
              columns={riskColumns}
              data={riskSummary as unknown as Record<string, unknown>[]}
              emptyMessage="Нет поставщиков с задержками"
              emptyIcon={<ShieldAlert className="w-10 h-10 text-zinc-300 dark:text-zinc-600 mx-auto" />}
            />
          </Card>
        </section>
      </div>
    </div>
  )
}
