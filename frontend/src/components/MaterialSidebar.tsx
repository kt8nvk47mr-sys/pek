import { useState } from 'react'

interface MaterialNode {
  id: string
  label: string
  children?: MaterialNode[]
}

const MATERIAL_TREE: MaterialNode[] = [
  {
    id: 'chain',
    label: 'Производственная цепочка',
    children: [
      { id: 'bauxite', label: 'Бокситы' },
      { id: 'naoh', label: 'Каустическая сода' },
      { id: 'alumina', label: 'Глинозём' },
      {
        id: 'carbon',
        label: 'Углеродное сырьё',
        children: [
          { id: 'pitch', label: 'Каменноугольный пек' },
          { id: 'coke', label: 'Нефтяной кокс' },
        ],
      },
      { id: 'anodes', label: 'Аноды' },
      {
        id: 'energy',
        label: 'Энергия',
        children: [
          { id: 'electricity', label: 'Электроэнергия' },
          { id: 'gas', label: 'Газ' },
          { id: 'oil', label: 'Нефть/Дизель' },
          { id: 'coal', label: 'Уголь' },
        ],
      },
      { id: 'cryolite', label: 'Криолит и фториды' },
      { id: 'ligature', label: 'Лигатура' },
      { id: 'flux', label: 'Флюсы и добавки' },
      { id: 'refractory', label: 'Огнеупоры' },
    ],
  },
]

function TreeNode({
  node,
  depth = 0,
  selectedId,
  onSelect,
}: {
  node: MaterialNode
  depth?: number
  selectedId: string | null
  onSelect: (id: string) => void
}) {
  const [expanded, setExpanded] = useState(depth < 1)
  const hasChildren = node.children && node.children.length > 0
  const isSelected = selectedId === node.id

  return (
    <div>
      <button
        onClick={() => {
          if (hasChildren) setExpanded(!expanded)
          onSelect(node.id)
        }}
        className={`w-full text-left px-2 py-1.5 rounded-lg text-sm flex items-center gap-1 transition-colors duration-100
          ${isSelected
            ? 'bg-blue-600/10 text-blue-600 dark:text-blue-400 font-medium'
            : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-800 dark:hover:text-slate-100'
          }`}
        style={{ paddingLeft: `${depth * 16 + 8}px` }}
        aria-expanded={hasChildren ? expanded : undefined}
      >
        {hasChildren && (
          <span className="text-[10px] text-slate-400 w-3 text-center select-none">
            {expanded ? '▼' : '▶'}
          </span>
        )}
        {!hasChildren && <span className="w-3" />}
        <span className="truncate">{node.label}</span>
      </button>
      {expanded && hasChildren && (
        <div>
          {node.children!.map((child) => (
            <TreeNode
              key={child.id}
              node={child}
              depth={depth + 1}
              selectedId={selectedId}
              onSelect={onSelect}
            />
          ))}
        </div>
      )}
    </div>
  )
}

interface MaterialSidebarProps {
  onSelect: (id: string) => void
  selectedId?: string | null
}

export default function MaterialSidebar({ onSelect, selectedId = null }: MaterialSidebarProps) {
  return (
    <nav className="w-56 shrink-0 border-r border-black/[0.06] dark:border-white/[0.06] bg-slate-50 dark:bg-slate-950 p-2 overflow-y-auto" aria-label="Сырьё и материалы">
      <h3 className="px-2 py-1 text-xs font-semibold uppercase tracking-wide text-slate-400 dark:text-slate-500">
        Сырьё и материалы
      </h3>
      <div className="mt-1">
        {MATERIAL_TREE.map((node) => (
          <TreeNode key={node.id} node={node} selectedId={selectedId} onSelect={onSelect} />
        ))}
      </div>
    </nav>
  )
}
