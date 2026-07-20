import { useState } from 'react'
import { Globe } from 'lucide-react'
import { Card, Badge } from './ui'
import Pagination from './Pagination'
import { useGlobalFlows } from '../hooks'
import { PAGE_SIZE } from '../lib/constants'

// ponytail: упрощённые координаты центров стран для SVG-карты.
// Данные из global_trade_flows — добавляй новые страны сюда.
const COUNTRY_COORDS: Record<string, { x: number; y: number }> = {
  'Россия': { x: 65, y: 28 },
  'Китай': { x: 78, y: 40 },
  'Индия': { x: 70, y: 48 },
  'ЕС': { x: 50, y: 30 },
  'Турция': { x: 57, y: 38 },
  'Южная Корея': { x: 85, y: 38 },
  'Австралия': { x: 85, y: 65 },
  'Гвинея': { x: 45, y: 52 },
  'Бразилия': { x: 28, y: 62 },
  'США': { x: 20, y: 35 },
  'Саудовская Аравия': { x: 60, y: 48 },
  'Япония': { x: 88, y: 36 },
}

const MATERIAL_COLORS: Record<string, string> = {
  pitch: '#3b82f6',
  petcoke: '#f59e0b',
}

const MATERIAL_LABELS: Record<string, string> = {
  pitch: 'Пек',
  petcoke: 'Нефтяной кокс',
}

export default function WorldMap() {
  const [filter, setFilter] = useState<'all' | 'pitch' | 'petcoke'>('all')
  const [page, setPage] = useState(1)
  const { data, isLoading: loading, isError } = useGlobalFlows()
  const flows = data?.flows ?? []

  const filtered = filter === 'all' ? flows : flows.filter(f => f.material === filter)
  const maxVolume = Math.max(...filtered.map(f => f.volume_tons), 1)

  const total = filtered.length
  const paged = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)

  const totalByMaterial = flows.reduce((acc, f) => {
    acc[f.material] = (acc[f.material] || 0) + f.volume_tons
    return acc
  }, {} as Record<string, number>)

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96 text-neutral-500">
        <Globe className="w-5 h-5 mr-2 animate-pulse" />
        Загрузка...
      </div>
    )
  }

  if (isError) {
    return (
      <div className="flex items-center justify-center h-96 text-neutral-500">
        <Globe className="w-5 h-5 mr-2" />
        Ошибка загрузки данных
      </div>
    )
  }

  return (
    <div className="p-6 sm:p-8 space-y-6 animate-[fadeIn_0.4s_ease-out]">
      {/* Header */}
      <div className="mb-2">
        <h1 className="text-lg font-semibold text-slate-800 dark:text-slate-100 flex items-center gap-2">
          <Globe className="w-5 h-5 text-slate-400" />
          Мировые потоки
        </h1>
        <p className="text-sm text-neutral-500 mt-1">Торговые маршруты пека и нефтяного кокса</p>
      </div>

      {/* Фильтры */}
      <div className="flex gap-2">
        {(['all', 'pitch', 'petcoke'] as const).map((m) => (
          <button
            key={m}
            onClick={() => setFilter(m)}
            aria-pressed={filter === m}
            aria-label={m === 'all' ? 'Все материалы' : `Фильтр: ${MATERIAL_LABELS[m]}`}
            className={`px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 ${
              filter === m
                ? 'bg-slate-800 dark:bg-slate-200 text-white dark:text-slate-800'
                : 'bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 text-neutral-600 dark:text-neutral-400 hover:border-neutral-300 dark:hover:border-neutral-600'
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

      {/* Карта */}
      <Card className="p-6 overflow-hidden">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-4">
          Мировые потоки пека и кокса ({filtered.length} маршрутов)
        </h3>
        <svg viewBox="0 0 100 80" className="w-full h-auto" style={{ maxHeight: '500px' }}>
          {/* Фон */}
          <rect x="0" y="0" width="100" height="80" fill="#f8fafc" rx="2" className="dark:fill-neutral-900" />

          {/* Потоки (линии) */}
          {filtered.map((flow, i) => {
            const from = COUNTRY_COORDS[flow.source_country]
            const to = COUNTRY_COORDS[flow.dest_country]
            if (!from || !to) return null

            const strokeWidth = Math.max(0.3, (flow.volume_tons / maxVolume) * 2)
            const color = MATERIAL_COLORS[flow.material] || '#94a3b8'

            return (
              <g key={i}>
                <line
                  x1={from.x} y1={from.y}
                  x2={to.x} y2={to.y}
                  stroke={color}
                  strokeWidth={strokeWidth}
                  strokeOpacity={0.6}
                  markerEnd="url(#arrowhead)"
                />
              </g>
            )
          })}

          {/* Страны (точки) */}
          {Object.entries(COUNTRY_COORDS).map(([country, coords]) => {
            const totalVolume = filtered
              .filter(f => f.source_country === country || f.dest_country === country)
              .reduce((sum, f) => sum + f.volume_tons, 0)
            const size = Math.max(1, Math.min(3, totalVolume / 200000))

            return (
              <g key={country}>
                <circle
                  cx={coords.x} cy={coords.y}
                  r={size}
                  fill="#1e293b"
                  stroke="white"
                  strokeWidth={0.3}
                  className="dark:fill-slate-200 dark:stroke-slate-800"
                />
                <text
                  x={coords.x} y={coords.y - size - 0.5}
                  textAnchor="middle"
                  fontSize="1.8"
                  fill="#475569"
                  fontWeight="500"
                  className="dark:fill-slate-400"
                >
                  {country}
                </text>
              </g>
            )
          })}

          {/* Стрелка для направления */}
          <defs>
            <marker id="arrowhead" markerWidth="3" markerHeight="2" refX="2.5" refY="1" orient="auto">
              <polygon points="0 0, 3 1, 0 2" fill="#94a3b8" />
            </marker>
          </defs>
        </svg>
      </Card>

      {/* Таблица потоков */}
      <Card className="overflow-hidden">
        <table className="w-full text-sm">
          <caption className="sr-only">Мировые торговые потоки</caption>
          <thead>
            <tr className="border-b border-neutral-100 dark:border-neutral-800">
              <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Откуда</th>
              <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Куда</th>
              <th className="text-left px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Материал</th>
              <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">Объём, т</th>
              <th className="text-right px-5 py-3 text-xs font-medium text-neutral-500 uppercase tracking-wider">% от общего</th>
            </tr>
          </thead>
          <tbody>
            {paged.map((flow) => {
              const totalVolume = filtered.reduce((s, f) => s + f.volume_tons, 0)
              const pct = (flow.volume_tons / totalVolume * 100).toFixed(1)
              return (
                <tr key={`${flow.source_country}-${flow.dest_country}-${flow.material}`} className="border-b border-neutral-50 dark:border-neutral-800/50 hover:bg-neutral-50 dark:hover:bg-neutral-800/30 transition-colors">
                  <td className="px-5 py-3 font-medium text-slate-800 dark:text-slate-200">{flow.source_country}</td>
                  <td className="px-5 py-3 text-neutral-600 dark:text-neutral-400">{flow.dest_country}</td>
                  <td className="px-5 py-3">
                    <Badge variant={flow.material === 'pitch' ? 'neutral' : 'warning'}>
                      {MATERIAL_LABELS[flow.material]}
                    </Badge>
                  </td>
                  <td className="px-5 py-3 text-right font-medium text-slate-800 dark:text-slate-200">
                    {flow.volume_tons.toLocaleString()}
                  </td>
                  <td className="px-5 py-3 text-right text-neutral-500">{pct}%</td>
                </tr>
              )
            })}
          </tbody>
        </table>
        <Pagination page={page} pageSize={PAGE_SIZE} total={total} onChange={setPage} />
      </Card>
    </div>
  )
}
