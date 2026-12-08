import type { ModelReport } from '../api/schemas'
import { formatMetric } from '../lib/format'
import { METRIC_LABELS, TABLE_METRICS, seriesColor, type MetricKey } from './chartTheme'

function bestValue(models: ModelReport[], key: MetricKey): number | null {
  const values = models.map((m) => m.metrics[key]).filter((v): v is number => typeof v === 'number')
  if (values.length < 2) return null
  return METRIC_LABELS[key].lowerIsBetter ? Math.min(...values) : Math.max(...values)
}

/** Tüm metriklerin kesin değerleri. Grafiklerin metin karşılığıdır. */
export function MetricsTable({ models }: { models: ModelReport[] }) {
  const metrics = TABLE_METRICS.filter((key) => models.some((m) => typeof m.metrics[key] === 'number'))
  const best = Object.fromEntries(metrics.map((key) => [key, bestValue(models, key)])) as Record<MetricKey, number | null>

  return (
    <div className="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
      <table className="w-full min-w-[40rem] text-[15px]" data-testid="metrics-table">
        <caption className="sr-only">Modellerin test kümesindeki metrikleri. Her sütunun en iyi değeri kalın ve işaretli.</caption>
        <thead>
          <tr className="border-b border-rule-strong text-left text-sm text-ink-3">
            <th scope="col" className="py-2.5 pr-4 font-medium">
              Model
            </th>
            {metrics.map((key) => (
              <th key={key} scope="col" className="py-2.5 pl-3 text-right font-medium">
                {METRIC_LABELS[key].long}
                {METRIC_LABELS[key].lowerIsBetter ? <span className="block text-xs">düşük daha iyi</span> : null}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {models.map((model, index) => (
            <tr key={model.id} className="border-b border-rule last:border-0">
              <th scope="row" className="py-3 pr-4 text-left font-semibold text-ink">
                <span className="inline-flex items-center gap-2">
                  <span aria-hidden="true" className="size-2.5 rounded-[2px]" style={{ backgroundColor: seriesColor(index) }} />
                  {model.name}
                </span>
              </th>
              {metrics.map((key) => {
                const value = model.metrics[key]
                const isBest = typeof value === 'number' && best[key] === value
                return (
                  <td key={key} className={`tabular py-3 pl-3 text-right ${isBest ? 'font-bold text-ink' : 'text-ink-2'}`}>
                    {formatMetric(value)}
                    {isBest ? (
                      <span className="ml-1.5 inline-block rounded-[2px] bg-accent-soft px-1 text-[11px] font-semibold text-accent align-middle">
                        en iyi
                      </span>
                    ) : null}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
