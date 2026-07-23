import { useState, useRef } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Upload, FileText, ArrowRight, Check, X } from 'lucide-react'

interface ColumnMapping {
  csv_column: string
  table_column: string
  confidence: 'exact' | 'partial' | 'none'
}

interface ParsedCsv {
  headers: string[]
  row_count: number
  columns: { name: string; detected_type: string; sample_values: string[] }[]
  preview: string[][]
}

interface TableInfo {
  name: string
  columns: { name: string; type: string; notnull: boolean; pk: boolean }[]
}

type Step = 'upload' | 'select-table' | 'map-columns' | 'review' | 'done'

function StepIndicator({ current, total }: { current: number; total: number }) {
  return (
    <div className="flex items-center gap-2 mb-6">
      {Array.from({ length: total }, (_, i) => (
        <div key={i} className="flex items-center">
          <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
            i < current ? 'bg-green-500 text-white' :
            i === current ? 'bg-blue-500 text-white' :
            'bg-neutral-200 dark:bg-neutral-700 text-neutral-500'
          }`}>
            {i < current ? <Check size={16} /> : i + 1}
          </div>
          {i < total - 1 && <div className={`w-8 h-0.5 ${i < current ? 'bg-green-500' : 'bg-neutral-200 dark:bg-neutral-700'}`} />}
        </div>
      ))}
    </div>
  )
}

function UploadStep({ onUpload }: { onUpload: (file: File) => void }) {
  const fileRef = useRef<HTMLInputElement>(null)
  const [dragOver, setDragOver] = useState(false)

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file?.name.endsWith('.csv')) onUpload(file)
  }

  return (
    <div
      className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors ${
        dragOver ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20' : 'border-neutral-300 dark:border-neutral-600'
      }`}
      onDragOver={e => { e.preventDefault(); setDragOver(true) }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
    >
      <Upload size={48} className="mx-auto text-neutral-400 mb-4" />
      <p className="text-lg font-medium text-neutral-900 dark:text-white">
        Перетащите CSV файл сюда
      </p>
      <p className="text-neutral-500 dark:text-neutral-400 mt-2">
        или нажмите для выбора
      </p>
      <input
        ref={fileRef}
        type="file"
        accept=".csv"
        className="hidden"
        onChange={e => e.target.files?.[0] && onUpload(e.target.files[0])}
      />
      <button
        onClick={() => fileRef.current?.click()}
        className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
      >
        Выбрать файл
      </button>
    </div>
  )
}

function TableSelectStep({ selected, onSelect }: { selected: string; onSelect: (table: string) => void }) {
  const tables = ['purchases', 'quality', 'suppliers', 'inventory', 'logistics', 'contracts', 'budget_plan', 'petroleum_coke']

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
      {tables.map(table => (
        <button
          key={table}
          onClick={() => onSelect(table)}
          className={`p-3 rounded-lg border text-left text-sm ${
            selected === table
              ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
              : 'border-neutral-200 dark:border-neutral-700 hover:border-neutral-300'
          }`}
        >
          <FileText size={16} className="text-neutral-400 mb-1" />
          <div className="font-medium text-neutral-900 dark:text-white">{table}</div>
        </button>
      ))}
    </div>
  )
}

function MappingStep({ mapping, onChange }: {
  mapping: ColumnMapping[]
  onChange: (mapping: ColumnMapping[]) => void
}) {
  const tableQuery = useQuery<TableInfo>({
    queryKey: ['tableColumns', 'purchases'],
    queryFn: () => fetch('/api/import/tables/purchases/columns').then(r => r.json()),
  })

  const tableColumns = tableQuery.data?.columns || []

  const updateMapping = (csvCol: string, tableCol: string) => {
    onChange(mapping.map(m =>
      m.csv_column === csvCol ? { ...m, table_column: tableCol } : m
    ))
  }

  return (
    <div className="space-y-3">
      {mapping.map(m => (
        <div key={m.csv_column} className="flex items-center gap-3 p-3 bg-neutral-50 dark:bg-neutral-800 rounded-lg">
          <div className="flex-1">
            <div className="font-mono text-sm text-neutral-900 dark:text-white">{m.csv_column}</div>
            <div className="text-xs text-neutral-500">{m.confidence}</div>
          </div>
          <ArrowRight size={16} className="text-neutral-400" />
          <select
            value={m.table_column}
            onChange={e => updateMapping(m.csv_column, e.target.value)}
            className="flex-1 px-3 py-2 border border-neutral-200 dark:border-neutral-700 rounded-lg bg-white dark:bg-neutral-800 text-sm"
          >
            <option value="">-- пропустить --</option>
            {tableColumns.map(c => (
              <option key={c.name} value={c.name}>{c.name} ({c.type})</option>
            ))}
          </select>
          {m.confidence === 'exact' && <Check size={16} className="text-green-500" />}
          {m.confidence === 'none' && <X size={16} className="text-red-400" />}
        </div>
      ))}
    </div>
  )
}

function ReviewStep({ csvData, mapping }: { csvData: ParsedCsv; mapping: ColumnMapping[] }) {
  const mapped = mapping.filter(m => m.table_column)

  return (
    <div className="space-y-4">
      <div className="p-4 bg-neutral-50 dark:bg-neutral-800 rounded-lg">
        <div className="grid grid-cols-3 gap-4 text-sm">
          <div>
            <div className="text-neutral-500">Строк в CSV</div>
            <div className="text-lg font-bold text-neutral-900 dark:text-white">{csvData.row_count}</div>
          </div>
          <div>
            <div className="text-neutral-500">Колонок</div>
            <div className="text-lg font-bold text-neutral-900 dark:text-white">{csvData.headers.length}</div>
          </div>
          <div>
            <div className="text-neutral-500">Сопоставлено</div>
            <div className="text-lg font-bold text-green-600">{mapped.length}</div>
          </div>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full text-sm border border-neutral-200 dark:border-neutral-700">
          <thead>
            <tr className="bg-neutral-50 dark:bg-neutral-800">
              {mapped.map(m => (
                <th key={m.csv_column} className="px-3 py-2 text-left font-medium text-neutral-700 dark:text-neutral-300">
                  {m.table_column}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {csvData.preview.slice(0, 5).map((row, i) => (
              <tr key={i} className="border-t border-neutral-100 dark:border-neutral-800">
                {mapped.map(m => {
                  const idx = csvData.headers.indexOf(m.csv_column)
                  return (
                    <td key={m.csv_column} className="px-3 py-2 text-neutral-700 dark:text-neutral-300">
                      {row[idx] || ''}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default function CsvImport() {
  const [step, setStep] = useState<Step>('upload')
  const [csvData, setCsvData] = useState<ParsedCsv | null>(null)
  const [selectedTable, setSelectedTable] = useState('')
  const [mapping, setMapping] = useState<ColumnMapping[]>([])

  const parseMutation = useMutation({
    mutationFn: async (f: File) => {
      const form = new FormData()
      form.append('file', f)
      const res = await fetch('/api/import/parse', { method: 'POST', body: form })
      return res.json() as Promise<ParsedCsv>
    },
    onSuccess: (data) => {
      setCsvData(data)
      setMapping(data.columns.map(c => ({ csv_column: c.name, table_column: '', confidence: 'none' as const })))
      setStep('select-table')
    },
  })

  const handleUpload = (f: File) => {
    parseMutation.mutate(f)
  }

  const handleTableSelect = (table: string) => {
    setSelectedTable(table)
    setStep('map-columns')
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-neutral-900 dark:text-white">Импорт CSV</h1>
        <p className="text-neutral-500 dark:text-neutral-400 mt-1">
          Загрузка CSV файлов в базу данных
        </p>
      </div>

      <StepIndicator current={['upload', 'select-table', 'map-columns', 'review', 'done'].indexOf(step)} total={5} />

      {step === 'upload' && <UploadStep onUpload={handleUpload} />}
      {step === 'select-table' && <TableSelectStep selected={selectedTable} onSelect={handleTableSelect} />}
      {step === 'map-columns' && csvData && (
        <MappingStep mapping={mapping} onChange={setMapping} />
      )}
      {step === 'review' && csvData && <ReviewStep csvData={csvData} mapping={mapping} />}

      {step !== 'upload' && step !== 'done' && (
        <div className="flex gap-3">
          <button
            onClick={() => {
              const steps: Step[] = ['upload', 'select-table', 'map-columns', 'review']
              const idx = steps.indexOf(step)
              if (idx > 0) setStep(steps[idx - 1])
            }}
            className="px-4 py-2 border border-neutral-200 dark:border-neutral-700 rounded-lg"
          >
            Назад
          </button>
          {step === 'review' ? (
            <button className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
              Импортировать
            </button>
          ) : (
            <button
              onClick={() => {
                const steps: Step[] = ['upload', 'select-table', 'map-columns', 'review']
                const idx = steps.indexOf(step)
                if (idx < steps.length - 1) setStep(steps[idx + 1])
              }}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Далее
            </button>
          )}
        </div>
      )}
    </div>
  )
}
