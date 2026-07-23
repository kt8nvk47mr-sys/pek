import { useEffect, useRef } from 'react'
import { X } from 'lucide-react'
import { Card, Badge } from '../../components/ui'
import { Section, Loader } from './shared'
import { useFormulaDetail } from '../../hooks'

export default function FormulaDetailDrawer({ formulaId, onClose }: { formulaId: string; onClose: () => void }) {
  const { data: formula, isLoading } = useFormulaDetail(formulaId)
  const closeRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', handleKeyDown)
    closeRef.current?.focus()
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [onClose])

  if (isLoading) {
    return (
      <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30" onClick={onClose}
        role="dialog" aria-modal="true" aria-label="Загрузка формулы">
        <Card className="w-[520px] max-h-[80vh] p-8" onClick={(e) => e.stopPropagation()}>
          <Loader />
        </Card>
      </div>
    )
  }

  if (!formula) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30" onClick={onClose}
      role="dialog" aria-modal="true" aria-label="Детали формулы ценообразования">
      <Card
        className="w-[580px] max-h-[85vh] overflow-y-auto"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="sticky top-0 bg-white dark:bg-neutral-900 border-b border-neutral-100 dark:border-neutral-800 px-6 py-4 rounded-t-xl flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-slate-800 dark:text-slate-100">{formula.contract_id}</h2>
            <p className="text-xs text-neutral-500">{formula.supplier_id}</p>
          </div>
          <div className="flex items-center gap-3">
            <Badge variant={formula.formula_type === 'fixed' ? 'success' : formula.formula_type === 'floating' ? 'warning' : 'neutral'}>
              {formula.formula_type}
            </Badge>
            <button ref={closeRef} onClick={onClose} className="text-neutral-400 hover:text-slate-600 dark:hover:text-slate-300">
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Body */}
        <div className="p-6 space-y-5">
          <Section title="Базовая цена">
            <div className="flex items-baseline gap-2">
              <span className="text-xl font-semibold text-slate-800 dark:text-slate-100">{formula.base_price.value?.toLocaleString()}</span>
              <span className="text-xs text-neutral-500">{formula.base_price.unit}</span>
            </div>
            {formula.base_price.description && (
              <p className="text-xs text-neutral-400 mt-1">{formula.base_price.description}</p>
            )}
          </Section>

          {formula.indexation && (
            <Section title="Индексация">
              <div className="bg-amber-50/50 dark:bg-amber-950/20 border border-amber-200 dark:border-amber-900/40 rounded-xl p-3">
                <p className="text-sm text-slate-700 dark:text-slate-300">{formula.indexation.description}</p>
                <p className="text-xs text-neutral-400 mt-1">Единица: {formula.indexation.unit}</p>
              </div>
            </Section>
          )}

          {formula.premium_discount && formula.premium_discount.value !== 0 && (
            <Section title="Премия / Скидка">
              <div className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-full text-sm font-medium ${
                (formula.premium_discount.value ?? 0) > 0 ? 'bg-red-50 dark:bg-red-950/20 text-red-600' : 'bg-emerald-50 dark:bg-emerald-950/20 text-emerald-600'
              }`}>
                {(formula.premium_discount.value ?? 0) > 0 ? '+' : ''}{formula.premium_discount.value}%
              </div>
            </Section>
          )}

          {formula.volume_discount && (
            <Section title="Объёмная скидка">
              <div className="flex items-center gap-4">
                <div className="text-center">
                  <p className="text-xs text-neutral-400">Порог</p>
                  <p className="text-lg font-semibold text-slate-800 dark:text-slate-100">{formula.volume_discount.threshold_tons} т</p>
                </div>
                <div className="text-2xl text-neutral-300">→</div>
                <div className="text-center">
                  <p className="text-xs text-neutral-400">Скидка</p>
                  <p className="text-lg font-semibold text-emerald-600">{formula.volume_discount.discount_pct}%</p>
                </div>
              </div>
            </Section>
          )}

          {formula.logistics && (
            <Section title="Логистика">
              <div className="flex items-center gap-4">
                <div>
                  <p className="text-xs text-neutral-400">Стоимость доставки</p>
                  <p className="text-lg font-semibold text-slate-800 dark:text-slate-100">{formula.logistics.cost_per_ton?.toLocaleString()} ₽/т</p>
                </div>
                <Badge variant={formula.logistics.included ? 'success' : 'neutral'}>
                  {formula.logistics.included ? 'Включена в цену' : 'Оплачивается отдельно'}
                </Badge>
              </div>
            </Section>
          )}

          {formula.penalty_per_day_pct && (
            <Section title="Штраф за просрочку">
              <div className="bg-red-50/50 dark:bg-red-950/20 border border-red-200 dark:border-red-900/40 rounded-xl p-3">
                <p className="text-sm text-red-700 dark:text-red-400 font-medium">{formula.penalty_per_day_pct}% в день</p>
                <p className="text-xs text-red-400 mt-1">
                  Штраф = {formula.base_price.value?.toLocaleString()} × {formula.penalty_per_day_pct}% = {((formula.base_price.value ?? 0) * formula.penalty_per_day_pct / 100).toLocaleString()} ₽/т/день
                </p>
              </div>
            </Section>
          )}

          {(formula.valid_from || formula.valid_to) && (
            <Section title="Срок действия">
              <p className="text-sm text-slate-700 dark:text-slate-300">
                {formula.valid_from || '—'} — {formula.valid_to || '—'}
              </p>
            </Section>
          )}

          {formula.notes && (
            <Section title="Примечания">
              <p className="text-sm text-neutral-600 dark:text-neutral-400 whitespace-pre-wrap">{formula.notes}</p>
            </Section>
          )}
        </div>
      </Card>
    </div>
  )
}
