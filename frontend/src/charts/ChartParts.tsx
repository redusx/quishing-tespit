import type { ReactNode } from 'react'

export interface LegendItem {
  label: string
  color: string
  detail?: string
}

/** Grafiklerin üstünde tek satırlık açıklama. İki ve daha fazla seri varken her zaman gösterilir. */
export function ChartLegend({ items }: { items: LegendItem[] }) {
  return (
    <ul className="flex flex-wrap gap-x-5 gap-y-1.5 text-sm text-ink-2" aria-label="Açıklama">
      {items.map((item) => (
        <li key={item.label} className="inline-flex items-center gap-2">
          <span aria-hidden="true" className="size-2.5 rounded-[2px]" style={{ backgroundColor: item.color }} />
          {item.label}
          {item.detail ? <span className="tabular text-ink-3">{item.detail}</span> : null}
        </li>
      ))}
    </ul>
  )
}

export function ChartFigure({ title, description, children, legend }: { title: string; description?: string; children: ReactNode; legend?: ReactNode }) {
  return (
    <figure className="min-w-0">
      <figcaption>
        <h3 className="text-[15px] font-semibold text-ink">{title}</h3>
        {description ? <p className="mt-1 max-w-[62ch] text-sm leading-relaxed text-ink-3">{description}</p> : null}
      </figcaption>
      {legend ? <div className="mt-3">{legend}</div> : null}
      <div className="mt-4">{children}</div>
    </figure>
  )
}

interface TooltipRow {
  name?: string | number
  value?: unknown
  color?: string
}

interface TooltipLikeProps {
  active?: boolean
  label?: string | number
  payload?: ReadonlyArray<TooltipRow>
}

/** Recharts araç ipucu. Değerler metin renginde, seri kimliği yanındaki renkli işaretle verilir. */
export function makeTooltip(formatValue: (value: number) => string, formatLabel?: (label: string | number) => string) {
  return function ChartTooltip(props: unknown) {
    const { active, label, payload } = props as TooltipLikeProps
    if (!active || !payload || payload.length === 0) return null
    return (
      <div className="rounded-[4px] border border-rule bg-surface px-3 py-2 text-sm shadow-[0_2px_8px_rgba(21,32,43,0.08)]">
        {label !== undefined && label !== '' ? (
          <p className="mb-1 font-semibold text-ink">{formatLabel ? formatLabel(label) : String(label)}</p>
        ) : null}
        <ul className="space-y-0.5">
          {payload.map((row, index) => (
            <li key={`${row.name}-${index}`} className="flex items-center gap-2 text-ink-2">
              <span aria-hidden="true" className="size-2 rounded-[2px]" style={{ backgroundColor: row.color }} />
              <span>{row.name}</span>
              <span className="tabular ml-auto pl-3 font-semibold text-ink">
                {typeof row.value === 'number' ? formatValue(row.value) : String(row.value ?? '')}
              </span>
            </li>
          ))}
        </ul>
      </div>
    )
  }
}
