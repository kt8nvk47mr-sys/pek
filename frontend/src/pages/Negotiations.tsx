import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Users, Plus, Building2, Phone } from 'lucide-react'
import { Card, PageHeader, Button, DataTable, type Column } from '../components/ui'

interface Opponent {
  id: number
  name: string
  role: string
  company: string
  supplier_id: number | null
  supplier_name: string | null
  contact_info: string | null
  notes: string | null
  created_at: string
}

export default function Negotiations() {
  const [sortKey, setSortKey] = useState('name')
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc')
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ name: '', role: '', company: '', contact_info: '', notes: '' })

  const { data } = useQuery<{ opponents: Opponent[] }>({
    queryKey: ['opponents'],
    queryFn: () => fetch('/api/negotiations/opponents').then((r) => r.json()),
  })

  const opponents = data?.opponents ?? []

  const sorted = [...opponents].sort((a, b) => {
    const av = a[sortKey as keyof Opponent] ?? ''
    const bv = b[sortKey as keyof Opponent] ?? ''
    const cmp = String(av).localeCompare(String(bv))
    return sortDir === 'asc' ? cmp : -cmp
  })

  const handleSort = (key: string) => {
    if (sortKey === key) setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    else { setSortKey(key); setSortDir('asc') }
  }

  const handleCreate = async () => {
    const params = new URLSearchParams()
    params.set('name', form.name)
    params.set('role', form.role)
    params.set('company', form.company)
    if (form.contact_info) params.set('contact_info', form.contact_info)
    if (form.notes) params.set('notes', form.notes)
    await fetch(`/api/negotiations/opponents?${params.toString()}`, { method: 'POST' })
    setShowForm(false)
    setForm({ name: '', role: '', company: '', contact_info: '', notes: '' })
  }

  const columns: Column<Record<string, unknown>>[] = [
    {
      key: 'name',
      label: 'Имя',
      sortable: true,
      render: (item) => (
        <Link to={`/negotiations/${item.id}`} className="font-medium text-zinc-900 dark:text-zinc-100 hover:underline">
          {String(item.name)}
        </Link>
      ),
    },
    { key: 'role', label: 'Роль', sortable: true },
    {
      key: 'company',
      label: 'Компания',
      sortable: true,
      render: (item) => (
        <span className="inline-flex items-center gap-1">
          <Building2 className="w-3.5 h-3.5 text-zinc-400" />
          {String(item.company || '—')}
        </span>
      ),
    },
    {
      key: 'supplier_name',
      label: 'Поставщик',
      render: (item) => String(item.supplier_name || '—'),
    },
    {
      key: 'contact_info',
      label: 'Контакт',
      render: (item) => (
        <span className="inline-flex items-center gap-1">
          <Phone className="w-3.5 h-3.5 text-zinc-400" />
          {String(item.contact_info || '—')}
        </span>
      ),
    },
  ]

  return (
    <div>
      <PageHeader
        title="Оппоненты"
        description="Каталог оппонентов для переговоров"
        action={
          <Button onClick={() => setShowForm(!showForm)} size="sm">
            <Plus className="w-4 h-4 mr-1" />
            Добавить
          </Button>
        }
      />

      {showForm && (
        <Card className="mb-6 p-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            <input
              placeholder="Имя *"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="px-3 py-2 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900"
            />
            <input
              placeholder="Роль *"
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
              className="px-3 py-2 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900"
            />
            <input
              placeholder="Компания *"
              value={form.company}
              onChange={(e) => setForm({ ...form, company: e.target.value })}
              className="px-3 py-2 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900"
            />
            <input
              placeholder="Контакт"
              value={form.contact_info}
              onChange={(e) => setForm({ ...form, contact_info: e.target.value })}
              className="px-3 py-2 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900"
            />
            <input
              placeholder="Заметки"
              value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
              className="px-3 py-2 text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg bg-white dark:bg-zinc-900"
            />
            <div className="flex gap-2">
              <Button onClick={handleCreate} disabled={!form.name || !form.role || !form.company} size="sm">
                Сохранить
              </Button>
              <Button variant="ghost" onClick={() => setShowForm(false)} size="sm">
                Отмена
              </Button>
            </div>
          </div>
        </Card>
      )}

      <Card>
        <DataTable
          columns={columns}
          data={sorted as unknown as Record<string, unknown>[]}
          sortKey={sortKey}
          sortDir={sortDir}
          onSort={handleSort}
          emptyIcon={<Users className="w-8 h-8 text-zinc-300" />}
          emptyMessage="Оппоненты не найдены"
        />
      </Card>
    </div>
  )
}
