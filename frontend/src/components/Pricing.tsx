import { useEffect, useState, useCallback } from 'react'
import {
  BarChart, Bar, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, ReferenceLine, Cell
} from 'recharts'
import {
  getPricingFormulas, getFormulaDetail, calculatePrice, runSensitivity,
  runBacktest, compareContracts, getVolumeDiscount
} from '../api/client'
import ExportButton from './ExportButton'
import { typeColors, typeLabels, BreakdownRow, StatCard, Section, Loader } from './pricing/shared'
import type {
  PricingFormula, PriceCalcResult, SensitivityResult,
  CompareResult, VolumeDiscountResult, BacktestResult, FormulaDetail
} from '../types'

// ── Main Component ──────────────────────────────────────────────────────────

export default function Pricing() {
  const [tab, setTab] = useState<'formulas' | 'calculator' | 'backtest' | 'compare'>('formulas')
  const [detailFormulaId, setDetailFormulaId] = useState<string | null>(null)

  return (
    <div className="p-4 sm:p-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-slate-800 dark:text-slate-100">Ценообразование контрактов</h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">Формулы цен, калькулятор, backtest и анализ чувствительности</p>
        </div>
        <ExportButton table="contract_pricing_formulas" />
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-slate-100 dark:bg-slate-800 rounded-xl p-1 mb-8 w-full sm:w-fit overflow-x-auto">
        {([
          { key: 'formulas', label: 'Формулы', icon: '📋' },
          { key: 'calculator', label: 'Калькулятор', icon: '🧮' },
          { key: 'backtest', label: 'Backtest', icon: '📈' },
          { key: 'compare', label: 'Сравнение', icon: '⚖️' },
        ] as const).map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-5 py-2.5 rounded-lg text-sm font-medium transition-all ${
              tab === t.key
                ? 'bg-white dark:bg-slate-700 text-slate-800 dark:text-slate-100 shadow-sm'
                : 'text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200'
            }`}
          >
            <span className="mr-2">{t.icon}</span>
            {t.label}
          </button>
        ))}
      </div>

      {tab === 'formulas' && <FormulasTab onShowDetail={setDetailFormulaId} />}
      {tab === 'calculator' && <CalculatorTab />}
      {tab === 'backtest' && <BacktestTab />}
      {tab === 'compare' && <CompareTab />}

      {/* Formula Detail Drawer */}
      {detailFormulaId && (
        <FormulaDetailDrawer
          formulaId={detailFormulaId}
          onClose={() => setDetailFormulaId(null)}
        />
      )}
    </div>
  )
}

// ── Formulas Tab ────────────────────────────────────────────────────────────

function FormulasTab({ onShowDetail }: { onShowDetail: (id: string) => void }) {
  const [formulas, setFormulas] = useState<PricingFormula[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<string>('all')
  const [supplierFilter, setSupplierFilter] = useState<string>('all')

  useEffect(() => {
    getPricingFormulas().then((data) => {
      setFormulas(data.formulas)
      setLoading(false)
    })
  }, [])

  const suppliers = [...new Set(formulas.map((f) => f.supplier_id))]

  const filtered = formulas.filter((f) => {
    if (filter !== 'all' && f.formula_type !== filter) return false
    if (supplierFilter !== 'all' && f.supplier_id !== supplierFilter) return false
    return true
  })

  const grouped = filtered.reduce<Record<string, PricingFormula[]>>((acc, f) => {
    ;(acc[f.supplier_id] ??= []).push(f)
    return acc
  }, {})

  if (loading) return <Loader />

  return (
    <div className="space-y-6">
      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <span className="text-sm text-slate-500">Тип:</span>
        {['all', 'fixed', 'floating', 'hybrid'].map((t) => (
          <button
            key={t}
            onClick={() => setFilter(t)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${
              filter === t
                ? 'bg-slate-800 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            {t === 'all' ? 'Все' : typeLabels[t]}
          </button>
        ))}
        <span className="text-slate-300 mx-1">|</span>
        <span className="text-sm text-slate-500">Поставщик:</span>
        <select
          value={supplierFilter}
          onChange={(e) => setSupplierFilter(e.target.value)}
          className="px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-100 text-slate-600 border-0 focus:ring-2 focus:ring-blue-500"
        >
          <option value="all">Все поставщики</option>
          {suppliers.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <span className="text-xs text-slate-400 ml-auto">{filtered.length} формул</span>
      </div>

      {/* Grouped by supplier */}
      {Object.entries(grouped).map(([supplier, items]) => (
        <div key={supplier} className="space-y-3">
          <div className="flex items-center gap-2">
            <h3 className="text-sm font-semibold text-slate-700">{supplier}</h3>
            <span className="text-xs text-slate-400">({items.length})</span>
          </div>
          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-slate-50 border-b border-slate-100">
                    <th className="text-left px-5 py-3 font-medium text-slate-500">Контракт</th>
                    <th className="text-left px-5 py-3 font-medium text-slate-500">Тип</th>
                    <th className="text-right px-5 py-3 font-medium text-slate-500">Базовая цена</th>
                    <th className="text-left px-5 py-3 font-medium text-slate-500">Индексация</th>
                    <th className="text-right px-5 py-3 font-medium text-slate-500">Премия/Скидка</th>
                    <th className="text-right px-5 py-3 font-medium text-slate-500">Логистика</th>
                    <th className="text-right px-5 py-3 font-medium text-slate-500">Штраф/день</th>
                    <th className="text-left px-5 py-3 font-medium text-slate-500">Действует</th>
                    <th className="px-5 py-3"></th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((f) => (
                    <tr key={f.formula_id} className="border-b border-slate-50 hover:bg-slate-50/50 transition">
                      <td className="px-5 py-3 font-medium text-slate-800">{f.contract_id}</td>
                      <td className="px-5 py-3">
                        <span className={`px-2 py-1 rounded-md text-xs font-medium ${typeColors[f.formula_type] || ''}`}>
                          {typeLabels[f.formula_type]}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-right font-medium text-slate-800">
                        {f.base_price.toLocaleString()} {f.currency}
                      </td>
                      <td className="px-5 py-3 text-xs text-slate-500 max-w-[180px] truncate">
                        {f.indexation || '—'}
                      </td>
                      <td className={`px-5 py-3 text-right font-medium ${
                        (f.premium_discount ?? 0) < 0 ? 'text-emerald-600' : (f.premium_discount ?? 0) > 0 ? 'text-red-500' : 'text-slate-400'
                      }`}>
                        {f.premium_discount != null ? `${f.premium_discount > 0 ? '+' : ''}${f.premium_discount}%` : '—'}
                      </td>
                      <td className="px-5 py-3 text-right text-slate-600">
                        {f.logistics_cost_per_ton ? `${f.logistics_cost_per_ton.toLocaleString()} ₽` : '—'}
                      </td>
                      <td className="px-5 py-3 text-right text-slate-600">
                        {f.penalty_per_day_pct ? `${f.penalty_per_day_pct}%` : '—'}
                      </td>
                      <td className="px-5 py-3 text-xs text-slate-500">
                        {f.valid_from && f.valid_to
                          ? `${f.valid_from} — ${f.valid_to}`
                          : '—'}
                      </td>
                      <td className="px-5 py-3">
                        <button
                          onClick={() => onShowDetail(f.formula_id)}
                          className="text-xs text-blue-600 hover:text-blue-800 font-medium"
                        >
                          Детали
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

// ── Calculator Tab ──────────────────────────────────────────────────────────

function CalculatorTab() {
  const [formulas, setFormulas] = useState<PricingFormula[]>([])
  const [selectedContract, setSelectedContract] = useState('')
  const [volume, setVolume] = useState(500)
  const [fxRate, setFxRate] = useState(85)
  const [fxBase, setFxBase] = useState(85)
  const [cpi, setCpi] = useState(100)
  const [cpiBase, setCpiBase] = useState(100)
  const [commodity, setCommodity] = useState(0)
  const [commodityBase, setCommodityBase] = useState(1)

  const [result, setResult] = useState<PriceCalcResult | null>(null)
  const [sensitivity, setSensitivity] = useState<SensitivityResult | null>(null)
  const [volumeDiscount, setVolumeDiscount] = useState<VolumeDiscountResult | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    getPricingFormulas().then((data) => setFormulas(data.formulas))
  }, [])

  const selectedFormula = formulas.find((f) => f.contract_id === selectedContract)

  const handleCalculate = useCallback(async () => {
    if (!selectedContract) return
    setLoading(true)
    try {
      const indices = { usd_rub: fxRate, usd_rub_base: fxBase, cpi, cpi_base: cpiBase, commodity_price: commodity, commodity_base: commodityBase }
      const [calc, sens, vd] = await Promise.all([
        calculatePrice(selectedContract, volume, indices),
        runSensitivity(selectedContract, volume, 10, indices),
        getVolumeDiscount(selectedContract),
      ])
      setResult(calc)
      setSensitivity(sens)
      setVolumeDiscount(vd)
    } finally {
      setLoading(false)
    }
  }, [selectedContract, volume, fxRate, fxBase, cpi, cpiBase, commodity, commodityBase])

  return (
    <div className="space-y-6">
      {/* Input Form */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
        <h3 className="text-lg font-semibold text-slate-800 mb-4">Параметры расчёта</h3>
        <div className="grid grid-cols-4 gap-5">
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1.5">Контракт</label>
            <select
              value={selectedContract}
              onChange={(e) => setSelectedContract(e.target.value)}
              className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">Выберите контракт</option>
              {[...new Set(formulas.map((f) => f.contract_id))].map((cid) => {
                const f = formulas.find((x) => x.contract_id === cid)
                return (
                  <option key={cid} value={cid}>
                    {cid} — {f?.supplier_id} ({f?.formula_type})
                  </option>
                )
              })}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1.5">Объём, тонн</label>
            <input
              type="number"
              value={volume}
              onChange={(e) => setVolume(Number(e.target.value))}
              className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1.5">Курс USD/RUB</label>
            <div className="flex gap-2">
              <input
                type="number"
                value={fxRate}
                onChange={(e) => setFxRate(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Текущий"
              />
              <input
                type="number"
                value={fxBase}
                onChange={(e) => setFxBase(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Базовый"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1.5">CPI (база=100)</label>
            <div className="flex gap-2">
              <input
                type="number"
                value={cpi}
                onChange={(e) => setCpi(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Текущий"
              />
              <input
                type="number"
                value={cpiBase}
                onChange={(e) => setCpiBase(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Базовый"
              />
            </div>
          </div>
        </div>

        {selectedFormula?.indexation?.toLowerCase().includes('сырьё') ||
         selectedFormula?.indexation?.toLowerCase().includes('lme') ||
         selectedFormula?.indexation?.toLowerCase().includes('platts') ? (
          <div className="grid grid-cols-2 gap-5 mt-4">
            <div>
              <label className="block text-xs font-medium text-slate-500 mb-1.5">Цена сырья (текущая)</label>
              <input
                type="number"
                value={commodity}
                onChange={(e) => setCommodity(Number(e.target.value))}
                className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-500 mb-1.5">Цена сырья (базовая при подписании)</label>
              <input
                type="number"
                value={commodityBase}
                onChange={(e) => setCommodityBase(Number(e.target.value))}
                className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>
        ) : null}

        <button
          onClick={handleCalculate}
          disabled={!selectedContract || loading}
          className="mt-5 px-6 py-2.5 bg-blue-600 text-white rounded-xl text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition"
        >
          {loading ? 'Расчёт...' : 'Рассчитать'}
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="grid grid-cols-3 gap-6">
          {/* Price Result */}
          <div className="col-span-1 bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
            <h3 className="text-sm font-medium text-slate-500 mb-1">Итоговая цена</h3>
            <p className="text-3xl font-bold text-slate-800">
              {result.final_price_ton.toLocaleString()} <span className="text-lg text-slate-400">{result.currency}/т</span>
            </p>
            <p className="text-sm text-slate-500 mt-2">
              Стоимость партии: <span className="font-semibold text-slate-700">{result.total_cost.toLocaleString()} {result.currency}</span>
            </p>
            <p className="text-xs text-slate-400 mt-1">
              {result.volume_tons} тонн × {result.final_price_ton.toLocaleString()} {result.currency}
            </p>

            <div className="mt-5 space-y-2">
              <BreakdownRow label="Базовая цена" value={result.breakdown.base_price_ton} currency={result.currency} />
              <BreakdownRow label="Индексация" value={result.breakdown.indexation_adjustment} currency={result.currency} accent />
              <BreakdownRow label="Премия/Скидка" value={result.breakdown.premium_discount_amount} currency={result.currency} accent />
              <BreakdownRow label="Объёмная скидка" value={-result.breakdown.volume_discount_amount} currency={result.currency} accent />
              <BreakdownRow label="Логистика" value={result.breakdown.logistics_cost_ton} currency={result.currency} accent />
              {result.breakdown.penalty_per_day > 0 && (
                <BreakdownRow label="Штраф/день" value={result.breakdown.penalty_per_day} currency={result.currency} isPercent />
              )}
            </div>
          </div>

          {/* Sensitivity Tornado Chart */}
          <div className="col-span-2 bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
            <h3 className="text-base font-semibold text-slate-800 mb-1">Sensitivity-анализ</h3>
            <p className="text-xs text-slate-400 mb-4">Влияние ±{sensitivity?.delta_pct}% изменения параметра на цену за тонну</p>
            {sensitivity && sensitivity.results.length > 0 ? (
              <SensitivityTornado results={sensitivity.results} />
            ) : (
              <p className="text-sm text-slate-400 text-center py-10">Нет данных для анализа</p>
            )}
          </div>
        </div>
      )}

      {/* Volume Discount */}
      {volumeDiscount && volumeDiscount.has_discount && (
        <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
          <h3 className="text-base font-semibold text-slate-800 mb-1">Прогрессивная шкала скидок</h3>
          <p className="text-xs text-slate-400 mb-4">
            Порог: {volumeDiscount.threshold_tons} тонн → скидка {volumeDiscount.discount_pct}%
          </p>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={volumeDiscount.tiers}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="volume_tons" tick={{ fontSize: 11, fill: '#64748b' }} label={{ value: 'Объём, т', position: 'bottom', offset: -5, fontSize: 11, fill: '#94a3b8' }} />
              <YAxis tick={{ fontSize: 11, fill: '#64748b' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: 'white', border: '1px solid #e2e8f0',
                  borderRadius: '12px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                }}
                formatter={(value: number, name: string) => {
                  if (name === 'effective_price') return [`${value.toLocaleString()} ₽/т`, 'Цена']
                  if (name === 'total_savings') return [`${value.toLocaleString()} ₽`, 'Экономия']
                  return [value, name]
                }}
              />
              <Legend />
              <Bar dataKey="effective_price" name="Цена за тонну" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="total_savings" name="Экономия на партии" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}

// ── Backtest Tab ────────────────────────────────────────────────────────────

function BacktestTab() {
  const [formulas, setFormulas] = useState<PricingFormula[]>([])
  const [selectedContract, setSelectedContract] = useState('')
  const [volume, setVolume] = useState(500)
  const [months, setMonths] = useState(6)
  const [fxRate, setFxRate] = useState(85)
  const [fxBase, setFxBase] = useState(85)
  const [result, setResult] = useState<BacktestResult | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    getPricingFormulas().then((data) => setFormulas(data.formulas))
  }, [])

  const handleBacktest = useCallback(async () => {
    if (!selectedContract) return
    setLoading(true)
    try {
      const data = await runBacktest(selectedContract, volume, months, {
        usd_rub: fxRate, usd_rub_base: fxBase,
      })
      setResult(data)
    } finally {
      setLoading(false)
    }
  }, [selectedContract, volume, months, fxRate, fxBase])

  return (
    <div className="space-y-6">
      {/* Input */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
        <h3 className="text-lg font-semibold text-slate-800 mb-4">Backtest формулы</h3>
        <p className="text-sm text-slate-500 mb-4">
          Сравнение расчётной цены по формуле с рыночными ценами за N месяцев
        </p>
        <div className="grid grid-cols-4 gap-5">
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1.5">Контракт</label>
            <select
              value={selectedContract}
              onChange={(e) => setSelectedContract(e.target.value)}
              className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Выберите контракт</option>
              {[...new Set(formulas.map((f) => f.contract_id))].map((cid) => {
                const f = formulas.find((x) => x.contract_id === cid)
                return <option key={cid} value={cid}>{cid} — {f?.supplier_id}</option>
              })}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1.5">Объём, тонн</label>
            <input type="number" value={volume} onChange={(e) => setVolume(Number(e.target.value))}
              className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1.5">Период, мес.</label>
            <input type="number" value={months} min={1} max={24} onChange={(e) => setMonths(Number(e.target.value))}
              className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1.5">Курс USD/RUB</label>
            <div className="flex gap-2">
              <input type="number" value={fxRate} onChange={(e) => setFxRate(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="Текущий" />
              <input type="number" value={fxBase} onChange={(e) => setFxBase(Number(e.target.value))}
                className="w-1/2 px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="Базовый" />
            </div>
          </div>
        </div>
        <button
          onClick={handleBacktest}
          disabled={!selectedContract || loading}
          className="mt-5 px-6 py-2.5 bg-blue-600 text-white rounded-xl text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition"
        >
          {loading ? 'Загрузка...' : 'Запустить backtest'}
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-6">
          {/* Summary Cards */}
          <div className="grid grid-cols-4 gap-4">
            <StatCard label="Ср. цена по формуле" value={`${result.summary.avg_formula_price.toLocaleString()} ₽`} accent="blue" />
            <StatCard label="Ср. рыночная цена" value={`${result.summary.avg_market_price.toLocaleString()} ₽`} accent="amber" />
            <StatCard
              label="Разница"
              value={`${result.summary.avg_diff_rub > 0 ? '+' : ''}${result.summary.avg_diff_rub.toLocaleString()} ₽ (${result.summary.avg_diff_pct > 0 ? '+' : ''}${result.summary.avg_diff_pct}%)`}
              accent={result.summary.avg_diff_rub > 0 ? 'red' : 'emerald'}
            />
            <StatCard
              label="Экономия при фиксации"
              value={`${result.summary.total_savings_if_fixed.toLocaleString()} ₽`}
              accent={result.summary.total_savings_if_fixed > 0 ? 'emerald' : 'red'}
            />
          </div>

          {/* Chart */}
          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
            <h3 className="text-base font-semibold text-slate-800 mb-4">Формула vs Рыночная цена</h3>
            <ResponsiveContainer width="100%" height={350}>
              <LineChart data={result.monthly}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="period" tick={{ fontSize: 11, fill: '#64748b' }} />
                <YAxis tick={{ fontSize: 11, fill: '#64748b' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'white', border: '1px solid #e2e8f0',
                    borderRadius: '12px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                  }}
                  formatter={(value: number, name: string) => {
                    if (name === 'formula_price') return [`${value.toLocaleString()} ₽`, 'По формуле']
                    if (name === 'market_price') return [`${value.toLocaleString()} ₽`, 'Рыночная']
                    return [value, name]
                  }}
                />
                <Legend formatter={(value) => value === 'formula_price' ? 'По формуле' : 'Рыночная'} />
                <Line type="monotone" dataKey="formula_price" stroke="#3b82f6" strokeWidth={2} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="market_price" stroke="#f59e0b" strokeWidth={2} dot={{ r: 4 }} strokeDasharray="5 5" />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Monthly Table */}
          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-100">
                  <th className="text-left px-5 py-3 font-medium text-slate-500">Месяц</th>
                  <th className="text-right px-5 py-3 font-medium text-slate-500">Цена по формуле</th>
                  <th className="text-right px-5 py-3 font-medium text-slate-500">Рыночная цена</th>
                  <th className="text-right px-5 py-3 font-medium text-slate-500">Разница, ₽</th>
                  <th className="text-right px-5 py-3 font-medium text-slate-500">Разница, %</th>
                  <th className="text-right px-5 py-3 font-medium text-slate-500">Экономия при фиксации</th>
                </tr>
              </thead>
              <tbody>
                {result.monthly.map((m) => (
                  <tr key={m.period} className="border-b border-slate-50 hover:bg-slate-50/50">
                    <td className="px-5 py-3 font-medium text-slate-800">{m.period}</td>
                    <td className="px-5 py-3 text-right text-blue-600 font-medium">{m.formula_price.toLocaleString()} ₽</td>
                    <td className="px-5 py-3 text-right text-amber-600 font-medium">{m.market_price.toLocaleString()} ₽</td>
                    <td className={`px-5 py-3 text-right font-medium ${m.diff_rub > 0 ? 'text-red-500' : 'text-emerald-600'}`}>
                      {m.diff_rub > 0 ? '+' : ''}{m.diff_rub.toLocaleString()} ₽
                    </td>
                    <td className={`px-5 py-3 text-right font-medium ${m.diff_pct > 0 ? 'text-red-500' : 'text-emerald-600'}`}>
                      {m.diff_pct > 0 ? '+' : ''}{m.diff_pct}%
                    </td>
                    <td className={`px-5 py-3 text-right font-medium ${m.savings_if_fixed > 0 ? 'text-emerald-600' : 'text-slate-400'}`}>
                      {m.savings_if_fixed > 0 ? `+${m.savings_if_fixed.toLocaleString()} ₽` : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}

// ── Compare Tab ─────────────────────────────────────────────────────────────

function CompareTab() {
  const [formulas, setFormulas] = useState<PricingFormula[]>([])
  const [selected, setSelected] = useState<string[]>([])
  const [volume, setVolume] = useState(500)
  const [result, setResult] = useState<CompareResult | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    getPricingFormulas().then((data) => setFormulas(data.formulas))
  }, [])

  const contracts = [...new Set(formulas.map((f) => f.contract_id))]

  const toggle = (cid: string) => {
    setSelected((prev) =>
      prev.includes(cid) ? prev.filter((x) => x !== cid) : [...prev, cid]
    )
  }

  const handleCompare = async () => {
    if (selected.length < 2) return
    setLoading(true)
    try {
      const data = await compareContracts(selected, volume)
      setResult(data)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
        <h3 className="text-lg font-semibold text-slate-800 mb-4">Выберите контракты для сравнения</h3>
        <div className="flex flex-wrap gap-2 mb-4">
          {contracts.map((cid) => {
            const f = formulas.find((x) => x.contract_id === cid)
            const isSelected = selected.includes(cid)
            return (
              <button
                key={cid}
                onClick={() => toggle(cid)}
                className={`px-4 py-2 rounded-xl text-sm font-medium border transition ${
                  isSelected
                    ? 'bg-blue-600 text-white border-blue-600'
                    : 'bg-white text-slate-600 border-slate-200 hover:border-blue-300'
                }`}
              >
                {cid} <span className="text-xs opacity-70">({f?.supplier_id})</span>
              </button>
            )
          })}
        </div>
        <div className="flex items-center gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1">Объём, тонн</label>
            <input
              type="number"
              value={volume}
              onChange={(e) => setVolume(Number(e.target.value))}
              className="w-32 px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <button
            onClick={handleCompare}
            disabled={selected.length < 2 || loading}
            className="mt-5 px-6 py-2.5 bg-blue-600 text-white rounded-xl text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition"
          >
            {loading ? 'Сравнение...' : `Сравнить (${selected.length})`}
          </button>
        </div>
      </div>

      {result && (
        <div className="space-y-6">
          <div className="grid grid-cols-3 gap-4">
            <StatCard label="Самый дешёвый" value={result.cheapest} accent="emerald" />
            <StatCard label="Самый дорогой" value={result.most_expensive} accent="red" />
            <StatCard label="Разброс цен" value={`${result.price_spread.toLocaleString()} ${result.currency}`} accent="amber" />
          </div>

          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
            <h3 className="text-base font-semibold text-slate-800 mb-4">Сравнение итоговых цен</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={result.contracts}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="contract_id" tick={{ fontSize: 11, fill: '#64748b' }} />
                <YAxis tick={{ fontSize: 11, fill: '#64748b' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'white', border: '1px solid #e2e8f0',
                    borderRadius: '12px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                  }}
                />
                <Bar dataKey="final_price_ton" name="Цена за тонну" radius={[8, 8, 0, 0]}>
                  {result.contracts.map((entry, i) => (
                    <Cell
                      key={i}
                      fill={entry.contract_id === result.cheapest ? '#10b981' : entry.contract_id === result.most_expensive ? '#ef4444' : '#3b82f6'}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-100">
                  <th className="text-left px-5 py-3 font-medium text-slate-500">Контракт</th>
                  <th className="text-left px-5 py-3 font-medium text-slate-500">Поставщик</th>
                  <th className="text-left px-5 py-3 font-medium text-slate-500">Тип</th>
                  <th className="text-right px-5 py-3 font-medium text-slate-500">Базовая</th>
                  <th className="text-right px-5 py-3 font-medium text-slate-500">Итого за тонну</th>
                  <th className="text-right px-5 py-3 font-medium text-slate-500">Стоимость партии</th>
                  <th className="text-left px-5 py-3 font-medium text-slate-500">Компоненты</th>
                </tr>
              </thead>
              <tbody>
                {result.contracts.map((c) => (
                  <tr key={c.contract_id} className="border-b border-slate-50 hover:bg-slate-50/50">
                    <td className="px-5 py-3 font-medium text-slate-800">{c.contract_id}</td>
                    <td className="px-5 py-3 text-slate-600">{c.supplier_id}</td>
                    <td className="px-5 py-3">
                      <span className={`px-2 py-1 rounded-md text-xs font-medium ${typeColors[c.formula_type] || ''}`}>
                        {c.formula_type}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-right text-slate-600">{c.base_price.toLocaleString()} {c.currency}</td>
                    <td className="px-5 py-3 text-right font-bold text-slate-800">{c.final_price_ton.toLocaleString()} {c.currency}</td>
                    <td className="px-5 py-3 text-right text-slate-600">{c.total_cost.toLocaleString()} {c.currency}</td>
                    <td className="px-5 py-3 text-xs text-slate-500">
                      {c.components.map((comp) => `${comp.name}: ${comp.value > 0 ? '+' : ''}${comp.value.toFixed(1)}`).join(', ')}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}

// ── Formula Detail Drawer ───────────────────────────────────────────────────

function FormulaDetailDrawer({ formulaId, onClose }: { formulaId: string; onClose: () => void }) {
  const [formula, setFormula] = useState<FormulaDetail | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getFormulaDetail(formulaId).then((data) => {
      setFormula(data)
      setLoading(false)
    })
  }, [formulaId])

  if (loading) {
    return (
      <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30" onClick={onClose}>
        <div className="bg-white rounded-2xl shadow-2xl w-[520px] max-h-[80vh] p-8" onClick={(e) => e.stopPropagation()}>
          <Loader />
        </div>
      </div>
    )
  }

  if (!formula) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30" onClick={onClose}>
      <div
        className="bg-white rounded-2xl shadow-2xl w-[580px] max-h-[85vh] overflow-y-auto"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-slate-100 px-6 py-4 rounded-t-2xl flex items-center justify-between">
          <div>
            <h2 className="text-lg font-bold text-slate-800">{formula.contract_id}</h2>
            <p className="text-sm text-slate-500">{formula.supplier_id}</p>
          </div>
          <div className="flex items-center gap-3">
            <span className={`px-3 py-1 rounded-lg text-xs font-medium ${typeColors[formula.formula_type] || ''}`}>
              {formula.formula_type}
            </span>
            <button onClick={onClose} className="text-slate-400 hover:text-slate-600 text-xl leading-none">&times;</button>
          </div>
        </div>

        {/* Body */}
        <div className="p-6 space-y-5">
          {/* Base Price */}
          <Section title="Базовая цена">
            <div className="flex items-baseline gap-2">
              <span className="text-2xl font-bold text-slate-800">{formula.base_price.value?.toLocaleString()}</span>
              <span className="text-sm text-slate-500">{formula.base_price.unit}</span>
            </div>
            {formula.base_price.description && (
              <p className="text-xs text-slate-400 mt-1">{formula.base_price.description}</p>
            )}
          </Section>

          {/* Indexation */}
          {formula.indexation && (
            <Section title="Индексация">
              <div className="bg-amber-50 border border-amber-100 rounded-xl p-3">
                <p className="text-sm text-slate-700">{formula.indexation.description}</p>
                <p className="text-xs text-slate-400 mt-1">Единица: {formula.indexation.unit}</p>
              </div>
            </Section>
          )}

          {/* Premium/Discount */}
          {formula.premium_discount && formula.premium_discount.value !== 0 && (
            <Section title="Премия / Скидка">
              <div className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm font-medium ${
                (formula.premium_discount.value ?? 0) > 0 ? 'bg-red-50 text-red-600' : 'bg-emerald-50 text-emerald-600'
              }`}>
                {(formula.premium_discount.value ?? 0) > 0 ? '+' : ''}{formula.premium_discount.value}%
              </div>
            </Section>
          )}

          {/* Volume Discount */}
          {formula.volume_discount && (
            <Section title="Объёмная скидка">
              <div className="flex items-center gap-4">
                <div className="text-center">
                  <p className="text-xs text-slate-400">Порог</p>
                  <p className="text-lg font-bold text-slate-800">{formula.volume_discount.threshold_tons} т</p>
                </div>
                <div className="text-2xl text-slate-300">→</div>
                <div className="text-center">
                  <p className="text-xs text-slate-400">Скидка</p>
                  <p className="text-lg font-bold text-emerald-600">{formula.volume_discount.discount_pct}%</p>
                </div>
              </div>
            </Section>
          )}

          {/* Logistics */}
          {formula.logistics && (
            <Section title="Логистика">
              <div className="flex items-center gap-4">
                <div>
                  <p className="text-xs text-slate-400">Стоимость доставки</p>
                  <p className="text-lg font-bold text-slate-800">{formula.logistics.cost_per_ton?.toLocaleString()} ₽/т</p>
                </div>
                <div className={`px-2 py-1 rounded text-xs font-medium ${
                  formula.logistics.included ? 'bg-blue-50 text-blue-600' : 'bg-slate-100 text-slate-500'
                }`}>
                  {formula.logistics.included ? 'Включена в цену' : 'Оплачивается отдельно'}
                </div>
              </div>
            </Section>
          )}

          {/* Penalty */}
          {formula.penalty_per_day_pct && (
            <Section title="Штраф за просрочку">
              <div className="bg-red-50 border border-red-100 rounded-xl p-3">
                <p className="text-sm text-red-700 font-medium">{formula.penalty_per_day_pct}% в день</p>
                <p className="text-xs text-red-400 mt-1">
                  Штраф = {formula.base_price.value?.toLocaleString()} × {formula.penalty_per_day_pct}% = {((formula.base_price.value ?? 0) * formula.penalty_per_day_pct / 100).toLocaleString()} ₽/т/день
                </p>
              </div>
            </Section>
          )}

          {/* Validity */}
          {(formula.valid_from || formula.valid_to) && (
            <Section title="Срок действия">
              <p className="text-sm text-slate-700">
                {formula.valid_from || '—'} — {formula.valid_to || '—'}
              </p>
            </Section>
          )}

          {/* Notes */}
          {formula.notes && (
            <Section title="Примечания">
              <p className="text-sm text-slate-600 whitespace-pre-wrap">{formula.notes}</p>
            </Section>
          )}
        </div>
      </div>
    </div>
  )
}

// ── Sensitivity Tornado Chart ───────────────────────────────────────────────

function SensitivityTornado({ results }: { results: SensitivityResult['results'] }) {
  const sorted = [...results].sort((a, b) => Math.abs(b.price_change) - Math.abs(a.price_change))

  return (
    <ResponsiveContainer width="100%" height={Math.max(200, sorted.length * 48)}>
      <BarChart data={sorted} layout="vertical" margin={{ left: 130, right: 30 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={false} />
        <XAxis
          type="number"
          tick={{ fontSize: 11, fill: '#64748b' }}
          tickFormatter={(v) => `${v > 0 ? '+' : ''}${v.toFixed(0)}`}
        />
        <YAxis
          type="category"
          dataKey="parameter"
          tick={{ fontSize: 12, fill: '#475569' }}
          width={130}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: 'white', border: '1px solid #e2e8f0',
            borderRadius: '12px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
          }}
          formatter={(value: number, _name: string, props: any) => {
            const p = props.payload
            return [
              `${p.price_before.toFixed(0)} → ${p.price_after.toFixed(0)} (${value > 0 ? '+' : ''}${value.toFixed(0)} ₽)`,
              `${p.parameter} (±${p.delta_pct}%)`,
            ]
          }}
        />
        <ReferenceLine x={0} stroke="#94a3b8" strokeWidth={1.5} />
        <Bar dataKey="price_change" radius={[0, 6, 6, 0]} barSize={28}>
          {sorted.map((entry, i) => (
            <Cell key={i} fill={entry.price_change > 0 ? '#ef4444' : '#10b981'} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
