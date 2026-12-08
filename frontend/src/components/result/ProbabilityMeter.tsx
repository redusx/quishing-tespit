import type { Verdict } from '../../api/types'
import { formatPercent } from '../../lib/format'
import { VERDICT_STYLES } from './verdictStyles'

interface Props {
  probability: number
  threshold: number | null
  verdict: Verdict
}

export function ProbabilityMeter({ probability, threshold, verdict }: Props) {
  const style = VERDICT_STYLES[verdict]
  const pct = Math.max(0, Math.min(1, probability)) * 100
  return (
    <div>
      <div className="flex items-baseline justify-between gap-4">
        <span className="text-sm font-medium text-ink-2">Zararlı olma olasılığı</span>
        <span className={`text-[28px] font-bold leading-none tracking-[-0.02em] ${style.text}`} data-testid="probability-value">
          {formatPercent(probability)}
        </span>
      </div>
      <div
        role="meter"
        aria-label="Zararlı olma olasılığı"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(pct)}
        aria-valuetext={formatPercent(probability)}
        className={`relative mt-3 h-2 w-full rounded-full ${style.track}`}
      >
        <div className={`h-full rounded-full ${style.fill}`} style={{ width: `${pct}%` }} />
        {threshold !== null ? (
          <span
            aria-hidden="true"
            className="absolute -top-1 h-4 w-0.5 rounded-full bg-ink"
            style={{ left: `calc(${threshold * 100}% - 1px)` }}
          />
        ) : null}
      </div>
      {threshold !== null ? (
        <p className="mt-2 text-xs text-ink-3">Dikey çizgi modelin karar eşiğini gösterir ({formatPercent(threshold)}).</p>
      ) : null}
    </div>
  )
}
