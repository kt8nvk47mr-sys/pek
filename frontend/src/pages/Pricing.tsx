import { useState } from 'react'
import { DollarSign, Calculator, TrendingUp, Scale } from 'lucide-react'
import ExportButton from '../components/ExportButton'
import FormulasTab from '../features/pricing/FormulasTab'
import CalculatorTab from '../features/pricing/CalculatorTab'
import BacktestTab from '../features/pricing/BacktestTab'
import CompareTab from '../features/pricing/CompareTab'
import FormulaDetailDrawer from '../features/pricing/FormulaDetailDrawer'

const TAB_ICONS = {
  formulas: DollarSign,
  calculator: Calculator,
  backtest: TrendingUp,
  compare: Scale,
}

export default function Pricing() {
  const [tab, setTab] = useState<'formulas' | 'calculator' | 'backtest' | 'compare'>('formulas')
  const [detailFormulaId, setDetailFormulaId] = useState<string | null>(null)

  return (
    <div className="p-6 sm:p-8 animate-fade-in">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-lg font-semibold text-slate-800 dark:text-slate-100 flex items-center gap-2">
            <DollarSign className="w-5 h-5 text-slate-400" />
            Ценообразование контрактов
          </h1>
          <p className="text-sm text-neutral-500 mt-1">Формулы цен, калькулятор, backtest и анализ чувствительности</p>
        </div>
        <ExportButton table="contract_pricing_formulas" />
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-neutral-100 dark:bg-neutral-800 rounded-full p-1 mb-8 w-full sm:w-fit overflow-x-auto" role="tablist" aria-label="Типы анализа">
        {([
          { key: 'formulas' as const, label: 'Формулы' },
          { key: 'calculator' as const, label: 'Калькулятор' },
          { key: 'backtest' as const, label: 'Backtest' },
          { key: 'compare' as const, label: 'Сравнение' },
        ]).map((t) => {
          const Icon = TAB_ICONS[t.key]
          return (
            <button
              key={t.key}
              onClick={() => setTab(t.key)}
              role="tab"
              aria-selected={tab === t.key}
              className={`flex items-center gap-1.5 px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 ${
                tab === t.key
                  ? 'bg-white dark:bg-neutral-900 text-slate-800 dark:text-slate-100 shadow-[0_1px_3px_rgba(0,0,0,0.08)]'
                  : 'text-neutral-500 hover:text-slate-700 dark:hover:text-slate-200'
              }`}
            >
              <Icon className="w-4 h-4" />
              {t.label}
            </button>
          )
        })}
      </div>

      {tab === 'formulas' && <FormulasTab onShowDetail={setDetailFormulaId} />}
      {tab === 'calculator' && <CalculatorTab />}
      {tab === 'backtest' && <BacktestTab />}
      {tab === 'compare' && <CompareTab />}

      {detailFormulaId && (
        <FormulaDetailDrawer
          formulaId={detailFormulaId}
          onClose={() => setDetailFormulaId(null)}
        />
      )}
    </div>
  )
}
