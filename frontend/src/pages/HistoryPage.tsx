import { useEffect, useState } from 'react'
import type { AnalysisResult } from '../api/types'
import { ResultPanel } from '../components/result/ResultPanel'
import { VERDICT_STYLES } from '../components/result/verdictStyles'
import { buttonPrimary, buttonQuiet, panel } from '../components/ui'
import { formatDateTime, formatPercent } from '../lib/format'
import { ROUTE_PATHS } from '../routing/useHashRoute'

interface Props {
  entries: AnalysisResult[]
  remove: (id: string) => void
  clear: () => void
}

export function HistoryPage({ entries, remove, clear }: Props) {
  const [selectedId, setSelectedId] = useState<string | null>(entries[0]?.id ?? null)
  const [confirming, setConfirming] = useState(false)
  const selected = entries.find((e) => e.id === selectedId) ?? null

  useEffect(() => {
    if (!confirming) return
    const timer = window.setTimeout(() => setConfirming(false), 4000)
    return () => window.clearTimeout(timer)
  }, [confirming])

  return (
    <div>
      <header className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-[2rem] font-bold leading-[1.08] tracking-[-0.025em] text-ink sm:text-display">Analiz geçmişi</h1>
          <p className="mt-4 max-w-[60ch] text-[17px] leading-relaxed text-ink-2">
            Son 50 analiz yalnızca bu tarayıcıda saklanır ve hiçbir sunucuya gönderilmez.
          </p>
        </div>
        {entries.length > 0 ? (
          <button
            type="button"
            className={buttonQuiet}
            onClick={() => {
              if (confirming) {
                clear()
                setSelectedId(null)
                setConfirming(false)
              } else setConfirming(true)
            }}
          >
            {confirming ? 'Tümünü silmek için tekrar tıklayın' : 'Geçmişi temizle'}
          </button>
        ) : null}
      </header>

      {entries.length === 0 ? (
        <section className={`${panel} mt-10 max-w-xl px-5 py-6`} data-testid="history-empty">
          <h2 className="text-lg font-semibold text-ink">Henüz analiz yok</h2>
          <p className="mt-2 leading-relaxed text-ink-2">Bir QR kodu veya bağlantıyı analiz ettiğinizde sonuç burada listelenir.</p>
          <a href={ROUTE_PATHS.analyze} className={`${buttonPrimary} mt-5`}>
            Analize başla
          </a>
        </section>
      ) : (
        <div className="mt-10 grid gap-10 lg:grid-cols-12">
          <ul className="divide-y divide-rule border-y border-rule lg:col-span-7" data-testid="history-list">
            {entries.map((entry) => {
              const style = VERDICT_STYLES[entry.verdict]
              const active = entry.id === selected?.id
              return (
                <li key={entry.id}>
                  <button
                    type="button"
                    aria-current={active ? 'true' : undefined}
                    onClick={() => setSelectedId(entry.id)}
                    className={`grid w-full grid-cols-[auto_minmax(0,1fr)_auto] items-start gap-x-4 gap-y-1 px-3 py-4 text-left transition-colors ${
                      active ? 'bg-surface' : 'hover:bg-surface/60'
                    }`}
                  >
                    <span aria-hidden="true" className={`mt-1.5 size-2.5 rounded-[2px] ${style.fill}`} />
                    <span className="min-w-0">
                      <span className="url-text block truncate text-[15px] text-ink">
                        <span className="font-semibold">{entry.url.registrableDomain}</span>
                        <span className="text-ink-3">{entry.url.rest}</span>
                      </span>
                      <span className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-ink-3">
                        <span className={`font-semibold ${style.text}`}>{style.title}</span>
                        <span>{formatDateTime(entry.analyzedAt)}</span>
                        {entry.source === 'demo' ? (
                          <span className="demo-hatch rounded-[2px] border border-caution-line px-1.5 text-xs font-semibold text-caution">Demo</span>
                        ) : (
                          <span>{entry.model.name}</span>
                        )}
                      </span>
                    </span>
                    <span className="tabular text-[15px] font-semibold text-ink">{formatPercent(entry.maliciousProbability)}</span>
                  </button>
                </li>
              )
            })}
          </ul>
          <div className="lg:col-span-5">
            <div className="lg:sticky lg:top-6">
              {selected ? (
                <ResultPanel
                  result={selected}
                  extraAction={
                    <button
                      type="button"
                      className={buttonQuiet}
                      onClick={() => {
                        remove(selected.id)
                        setSelectedId(null)
                      }}
                    >
                      Geçmişten sil
                    </button>
                  }
                />
              ) : (
                <p className="text-ink-3">Ayrıntısını görmek için listeden bir analiz seçin.</p>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
