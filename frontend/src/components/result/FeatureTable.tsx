import type { FeatureValue } from '../../api/schemas'
import { featureLabel } from '../../lib/featureLabels'
import { formatFeatureValue } from '../../lib/format'

/** Modelin döndürdüğü özellik değerleri. Yalnızca API yanıtındaki alanlar gösterilir. */
export function FeatureTable({ features }: { features: Record<string, FeatureValue> }) {
  const entries = Object.entries(features)
  if (entries.length === 0) return null
  return (
    <details className="group">
      <summary className="flex min-h-10 cursor-pointer list-none items-center justify-between gap-3 text-[15px] font-semibold text-ink">
        <span>Analiz edilen URL özellikleri ({entries.length})</span>
        <span aria-hidden="true" className="text-ink-3 transition-transform group-open:rotate-45">
          +
        </span>
      </summary>
      <table className="mt-2 w-full text-sm">
        <caption className="sr-only">Modelin bu bağlantı için hesapladığı özellikler</caption>
        <thead>
          <tr className="border-b border-rule text-left text-ink-3">
            <th scope="col" className="py-2 pr-3 font-medium">
              Özellik
            </th>
            <th scope="col" className="py-2 text-right font-medium">
              Değer
            </th>
          </tr>
        </thead>
        <tbody>
          {entries.map(([name, value]) => (
            <tr key={name} className="border-b border-rule/70 last:border-0">
              <th scope="row" className="py-2 pr-3 text-left font-normal text-ink-2">
                {featureLabel(name)}
                {featureLabel(name) !== name ? <span className="ml-2 text-xs text-ink-3">{name}</span> : null}
              </th>
              <td className="tabular py-2 text-right text-ink [overflow-wrap:anywhere]">{formatFeatureValue(value)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </details>
  )
}
