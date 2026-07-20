import { useState } from 'react'
import { Newspaper, TrendingUp, Building2, Scale, FlaskConical, Zap, ChevronDown, RefreshCw, Cloud } from 'lucide-react'
import type { DigestMarket } from '../api/types'
import { Card, Button, Badge } from './ui'
import { useDigestNews, useDigestMarket, useDigestKeywords } from '../hooks'

const topicIcons: Record<string, React.ComponentType<{ className?: string }>> = {
  prices: TrendingUp,
  competitors: Building2,
  regulatory: Scale,
  tech: FlaskConical,
  macro: Zap,
}

const topicBorderColors: Record<string, string> = {
  prices: 'border-blue-500',
  competitors: 'border-emerald-500',
  regulatory: 'border-amber-500',
  tech: 'border-purple-500',
  macro: 'border-red-500',
}

const topicBgColors: Record<string, string> = {
  prices: 'bg-blue-50/50 dark:bg-blue-950/20',
  competitors: 'bg-emerald-50/50 dark:bg-emerald-950/20',
  regulatory: 'bg-amber-50/50 dark:bg-amber-950/20',
  tech: 'bg-purple-50/50 dark:bg-purple-950/20',
  macro: 'bg-red-50/50 dark:bg-red-950/20',
}

function relativeDate(dateStr: string): string {
  if (!dateStr) return ''
  try {
    const d = new Date(dateStr)
    const now = new Date()
    const diff = now.getTime() - d.getTime()
    const days = Math.floor(diff / 86400000)
    if (days === 0) return 'сегодня'
    if (days === 1) return 'вчера'
    if (days < 7) return `${days} дн. назад`
    return d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
  } catch {
    return dateStr.slice(0, 10)
  }
}

export default function Digest() {
  const [expandedTopic, setExpandedTopic] = useState<string | null>(null)

  const { data: newsData, isLoading: newsLoading, error: newsError, refetch: refetchNews } = useDigestNews()
  const { data: market, isLoading: marketLoading } = useDigestMarket()
  const { data: keywordsData } = useDigestKeywords()

  const topics = newsData?.topics ?? {}
  const total = newsData?.total ?? 0
  const loading = newsLoading || marketLoading
  const error = newsError?.message ?? null

  const topicOrder = ['prices', 'competitors', 'regulatory', 'tech', 'macro']

  return (
    <div className="p-6 sm:p-8 max-w-6xl mx-auto space-y-6 animate-[fadeIn_0.4s_ease-out]">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-lg font-semibold text-slate-800 dark:text-slate-100 flex items-center gap-2">
            <Newspaper className="w-5 h-5 text-slate-400" />
            Алюминиевый дайджест
          </h1>
          <p className="text-sm text-neutral-500 mt-1">
            Новости для снабженцев — {total} материалов
          </p>
        </div>
        <Button
          onClick={() => refetchNews()}
          disabled={loading}
          variant="outline"
        >
          <RefreshCw className={`w-4 h-4 mr-1 ${loading ? 'animate-spin' : ''}`} />
          {loading ? 'Загрузка...' : 'Обновить'}
        </Button>
      </div>

      {error && (
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-xl p-4">
          <p className="text-sm text-red-600 dark:text-red-400">Ошибка загрузки новостей: {newsError?.message}</p>
          <button onClick={() => refetchNews()} className="mt-2 text-xs text-red-500 hover:text-red-700 underline">Повторить</button>
        </div>
      )}

      {/* Market data */}
      {market && <MarketSection market={market} />}

      {/* V5: Word Cloud */}
      {keywordsData?.words && keywordsData.words.length > 0 && (
        <Card className="p-5">
          <div className="flex items-center gap-2 mb-3">
            <Cloud className="w-4 h-4 text-slate-400" />
            <h3 className="text-xs font-semibold text-neutral-500 uppercase tracking-wide">Ключевые слова</h3>
          </div>
          <div className="flex flex-wrap gap-2 items-center justify-center py-2">
            {keywordsData.words.map((kw) => {
              const size = 12 + kw.weight * 16
              const opacity = 0.4 + kw.weight * 0.6
              return (
                <span
                  key={kw.text}
                  className="inline-block px-1.5 py-0.5 rounded cursor-default transition-transform hover:scale-110"
                  style={{
                    fontSize: `${size}px`,
                    opacity,
                    color: kw.weight > 0.7 ? '#2563EB' : kw.weight > 0.4 ? '#64748b' : '#94a3b8',
                    fontWeight: kw.weight > 0.6 ? 600 : 400,
                  }}
                  title={`${kw.text}: ${kw.count} раз`}
                >
                  {kw.text}
                </span>
              )
            })}
          </div>
        </Card>
      )}

      {/* News topics */}
      {loading && !error ? (
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-32 bg-neutral-100 dark:bg-neutral-800 rounded-xl animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="space-y-4">
          {topicOrder.map((key) => {
            const topic = topics[key]
            if (!topic || topic.items.length === 0) return null
            const isExpanded = expandedTopic === key || expandedTopic === null
            const Icon = topicIcons[key] || Newspaper
            return (
              <Card
                key={key}
                className={`overflow-hidden border-l-4 ${topicBorderColors[key] || ''} ${topicBgColors[key] || ''}`}
              >
                <button
                  onClick={() => setExpandedTopic(isExpanded && expandedTopic !== null ? null : key)}
                  className="w-full flex items-center justify-between px-5 py-4 hover:bg-neutral-50 dark:hover:bg-neutral-800/30 transition-colors"
                >
                  <div className="flex items-center gap-3">
                    <Icon className="w-5 h-5 text-slate-500 dark:text-slate-400" />
                    <h2 className="font-semibold text-sm text-slate-800 dark:text-slate-100">
                      {topic.label}
                    </h2>
                    <Badge variant="neutral">
                      {topic.items.length}
                    </Badge>
                  </div>
                  <ChevronDown className={`w-4 h-4 text-neutral-400 transition-transform ${isExpanded ? 'rotate-180' : ''}`} />
                </button>

                {isExpanded && (
                  <div className="border-t border-neutral-100 dark:border-neutral-800 divide-y divide-neutral-50 dark:divide-neutral-800/50">
                    {topic.items.map((item, i) => (
                      <a
                        key={i}
                        href={item.link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="block px-5 py-3 hover:bg-neutral-50 dark:hover:bg-neutral-800/30 transition-colors"
                      >
                        <div className="font-medium text-slate-800 dark:text-slate-100 text-sm leading-snug">
                          {item.title}
                        </div>
                        <div className="flex items-center gap-2 mt-1.5 text-xs text-neutral-500">
                          <span className="font-medium">{item.source}</span>
                          <span>·</span>
                          <span>{relativeDate(item.published)}</span>
                          {item.score > 0 && (
                            <>
                              <span>·</span>
                              <span className="text-blue-600 dark:text-blue-400">релевантность {item.score}</span>
                            </>
                          )}
                        </div>
                        {item.summary && (
                          <p className="mt-1 text-xs text-neutral-500 line-clamp-2">
                            {item.summary.slice(0, 150)}
                          </p>
                        )}
                      </a>
                    ))}
                  </div>
                )}
              </Card>
            )
          })}
        </div>
      )}
    </div>
  )
}

function MarketSection({ market }: { market: DigestMarket }) {
  const { currencies, commodities, stocks } = market

  const currencyEntries = Object.entries(currencies || {})
  const commodityEntries = Object.entries(commodities || {})

  if (currencyEntries.length === 0 && commodityEntries.length === 0) return null

  return (
    <Card className="p-5 space-y-4">
      <h3 className="text-xs font-semibold text-neutral-500 uppercase tracking-wide">
        Рыночные данные
      </h3>

      {currencyEntries.length > 0 && (
        <div>
          <div className="text-xs text-neutral-400 mb-2">Курсы валют (ЦБ РФ)</div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {currencyEntries.map(([code, info]) => (
              <div key={code} className="bg-neutral-50 dark:bg-neutral-800/50 rounded-lg p-3">
                <div className="text-xs text-neutral-500">{code}/RUB</div>
                <div className="text-base font-semibold text-slate-800 dark:text-slate-100">
                  {info.value.toFixed(2)}
                </div>
                {info.change !== undefined && info.change !== 0 && (
                  <div className={`text-xs font-medium ${info.change > 0 ? 'text-red-500' : 'text-emerald-600'}`}>
                    {info.change > 0 ? '+' : ''}{info.change.toFixed(2)} ({(info.change_pct ?? 0).toFixed(2)}%)
                  </div>
                )}
                <div className="text-[10px] text-neutral-400 mt-0.5 truncate">{info.name}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {commodityEntries.length > 0 && (
        <div>
          <div className="text-xs text-neutral-400 mb-2">Сырьё и энергоносители</div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {commodityEntries.map(([key, info]) => (
              <div key={key} className="bg-neutral-50 dark:bg-neutral-800/50 rounded-lg p-3">
                <div className="text-xs text-neutral-500">{key}</div>
                <div className="text-base font-semibold text-slate-800 dark:text-slate-100">
                  ${info.price}
                </div>
                <div className="text-[10px] text-neutral-400 mt-0.5 truncate">{info.source}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {stocks && stocks.aluminum_tonnes && (
        <div>
          <div className="text-xs text-neutral-400 mb-2">Складские запасы LME</div>
          <div className="bg-amber-50/50 dark:bg-amber-950/20 border border-amber-200 dark:border-amber-900/40 rounded-lg p-3 inline-block">
            <div className="text-xs text-amber-600 dark:text-amber-400 font-medium">Al запасы</div>
            <div className="text-base font-semibold text-amber-700 dark:text-amber-300">
              {stocks.aluminum_tonnes.toLocaleString()} т
            </div>
          </div>
        </div>
      )}
    </Card>
  )
}
