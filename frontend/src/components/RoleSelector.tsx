import { useRole, Role } from '../context/RoleContext'

const ROLES: { value: Role; label: string }[] = [
  { value: 'zakupshchik', label: 'Закупщик' },
  { value: 'analitik', label: 'Аналитик' },
  { value: 'rukovoditel', label: 'Руководитель' },
  { value: 'director', label: 'Директор' },
]

export default function RoleSelector() {
  const { role, setRole } = useRole()

  return (
    <select
      value={role}
      onChange={(e) => setRole(e.target.value as Role)}
      className="bg-white dark:bg-gray-800 border border-slate-200 dark:border-slate-700 rounded-lg px-3 py-1.5 text-sm font-medium text-slate-700 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500/50 cursor-pointer"
      aria-label="Выбор роли"
    >
      {ROLES.map((r) => (
        <option key={r.value} value={r.value}>{r.label}</option>
      ))}
    </select>
  )
}
