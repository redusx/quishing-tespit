import type { Benchmark } from '../api/schemas'
import { formatMetric, formatPercent } from '../lib/format'

/** Aynı veri setinde yayımlanmış çalışmalar ile bu projenin sonuçları, doğruluğa göre sıralı */
export function BenchmarkTable({ benchmark }: { benchmark: Benchmark }) {
  const rows = [...benchmark.rows].sort((a, b) => (b.accuracy ?? 0) - (a.accuracy ?? 0))
  const bestLit = Math.max(...benchmark.rows.filter((r) => !r.ours).map((r) => r.accuracy ?? 0))
  return (
    <div>
      <h3 className="text-base font-semibold text-ink">{benchmark.name}</h3>
      {benchmark.description ? <p className="mt-1 max-w-[75ch] text-sm leading-relaxed text-ink-3">{benchmark.description}</p> : null}
      <p className="mt-1 text-xs text-ink-3">{benchmark.protocol}</p>
      <div className="-mx-4 mt-3 overflow-x-auto px-4 sm:mx-0 sm:px-0">
        <table className="w-full min-w-[40rem] text-[15px]" data-testid={`benchmark-${benchmark.id}`}>
          <caption className="sr-only">{benchmark.name}: yayımlanmış sonuçlar ve bu projenin sonuçları</caption>
          <thead>
            <tr className="border-b border-rule-strong text-left text-sm text-ink-3">
              <th scope="col" className="py-2.5 pr-4 font-medium">Model</th>
              <th scope="col" className="py-2.5 pr-4 font-medium">Kaynak</th>
              <th scope="col" className="py-2.5 pl-3 text-right font-medium">Doğruluk</th>
              <th scope="col" className="py-2.5 pl-3 text-right font-medium">F1</th>
              <th scope="col" className="py-2.5 pl-3 text-right font-medium">ROC-AUC</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={`${r.source}-${r.model}`} className={`border-b border-rule last:border-0 ${r.ours ? '' : 'bg-paper/60'}`}>
                <th scope="row" className="py-3 pr-4 text-left font-semibold text-ink">
                  {r.model}
                  {r.note ? <span className="mt-0.5 block text-xs font-normal text-ink-3">{r.note}</span> : null}
                </th>
                <td className="py-3 pr-4 text-sm whitespace-nowrap">
                  {r.ours ? (
                    <span className="rounded-[3px] bg-accent-soft px-1.5 py-0.5 text-xs font-semibold text-accent">Bu proje</span>
                  ) : r.link ? (
                    <a href={r.link} target="_blank" rel="noreferrer noopener" className="text-ink-2 underline decoration-rule-strong underline-offset-2">
                      {r.source}
                    </a>
                  ) : (
                    <span className="text-ink-2">{r.source}</span>
                  )}
                </td>
                <td className={`tabular py-3 pl-3 text-right ${r.ours && (r.accuracy ?? 0) > bestLit ? 'font-bold text-safe' : 'text-ink'}`}>
                  {r.accuracy == null ? '—' : formatPercent(r.accuracy)}
                  {r.accuracy_std ? <span className="block text-xs font-normal text-ink-3">± {formatPercent(r.accuracy_std)}</span> : null}
                </td>
                <td className="tabular py-3 pl-3 text-right text-ink-2">{formatMetric(r.f1)}</td>
                <td className="tabular py-3 pl-3 text-right text-ink-2">{formatMetric(r.roc_auc)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
