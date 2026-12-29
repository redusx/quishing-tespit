import type { BenchmarkRow, MetricsReport } from '../api/schemas'
import { formatPercentFixed } from '../lib/format'

export interface ComparisonRow {
  name: string
  accuracy: number
  highlight: boolean
  source?: string
  link?: string | null
}

export interface Comparison {
  id: string
  title: string
  rows: ComparisonRow[]
}

const byAccuracy = (a: ComparisonRow, b: ComparisonRow) => b.accuracy - a.accuracy

function toRow(row: BenchmarkRow): ComparisonRow {
  const ours = row.group === 'ours'
  return {
    name: row.model,
    accuracy: row.accuracy ?? 0,
    highlight: ours,
    // Kendi deneylerimizde kaynak yazmaya gerek yok; literatürde makaleye bağlantı verilir.
    ...(row.group === 'literature' ? { source: row.source, link: row.link } : {}),
  }
}

/**
 * Sayfada gösterilecek doğruluk karşılaştırmaları. Raporun ilk kıyas kümesi kullanılır; hepsi aynı veride ölçülmüştür.
 * Kıyas kümesi olmayan raporlarda (örnek demo dosyası) rapordaki modeller birbiriyle karşılaştırılır.
 */
export function comparisonsOf(report: MetricsReport): Comparison[] {
  const rows = (report.benchmarks?.[0]?.rows ?? []).filter((r) => r.group && r.accuracy != null)
  const ours = rows.filter((r) => r.group === 'ours')
  if (ours.length > 0) {
    const pick = (group: BenchmarkRow['group']) => [...ours, ...rows.filter((r) => r.group === group)].map(toRow).sort(byAccuracy)
    return [
      { id: 'ml', title: 'Diğer makine öğrenmesi modelleri', rows: pick('ml_baseline') },
      { id: 'literature', title: 'Literatürdeki modeller', rows: pick('literature') },
    ].filter((c) => c.rows.length > ours.length)
  }
  if (report.models.length < 2) return []
  const all = report.models.map((m) => ({ name: m.name, accuracy: m.metrics.accuracy, highlight: false })).sort(byAccuracy)
  return [{ id: 'models', title: 'Modellerin doğruluğu', rows: all }]
}

/** Yatay çubuklarla doğruluk karşılaştırması. Çubuklar sıfırdan başlar, değer her satırda yazılıdır. */
export function ModelComparison({ comparison }: { comparison: Comparison }) {
  return (
    <section
      aria-labelledby={`comparison-${comparison.id}`}
      data-testid={`comparison-${comparison.id}`}
      className="rounded-[10px] border border-rule bg-surface p-6 sm:p-8"
    >
      <h3 id={`comparison-${comparison.id}`} className="text-[22px] font-bold tracking-[-0.01em] text-ink">
        {comparison.title}
      </h3>
      <ul className="mt-6 space-y-6">
        {comparison.rows.map((row) => (
          <li key={`${row.name}-${row.source ?? ''}`}>
            <div className="flex items-end justify-between gap-4">
              <div>
                <p className={`text-lg leading-snug text-ink ${row.highlight ? 'font-bold' : 'font-medium'}`}>{row.name}</p>
                {row.source ? (
                  row.link ? (
                    <a
                      href={row.link}
                      target="_blank"
                      rel="noreferrer noopener"
                      className="text-base text-ink-2 underline decoration-rule-strong underline-offset-4 hover:text-ink"
                    >
                      {row.source}
                    </a>
                  ) : (
                    <p className="text-base text-ink-2">{row.source}</p>
                  )
                ) : null}
              </div>
              <p className={`text-[28px] font-extrabold leading-none tracking-[-0.02em] ${row.highlight ? 'text-accent' : 'text-ink'}`}>
                {formatPercentFixed(row.accuracy)}
              </p>
            </div>
            <div aria-hidden="true" className="mt-2.5 h-5 rounded-[3px] bg-paper">
              <div className={`h-full rounded-[3px] ${row.highlight ? 'bg-accent' : 'bg-rule-strong'}`} style={{ width: `${row.accuracy * 100}%` }} />
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}
