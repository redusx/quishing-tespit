import { useId } from 'react'
import { featureLabel } from '../../lib/featureLabels'
import { formatNumber } from '../../lib/format'

interface Props {
  items: { name: string; importance: number }[]
  type: 'local' | 'global' | null
}

const TITLES = {
  local: 'Bu karara en çok etki eden özellikler',
  global: 'Modelin genel olarak en çok kullandığı özellikler',
  none: 'Modelin döndürdüğü önemli özellikler',
} as const

/**
 * Modelin döndürdüğü açıklamayı gösterir. İşaretli değerler (SHAP gibi) ortadan iki yöne,
 * işaretsiz değerler soldan sağa çizilir. Model açıklama döndürmezse bu bileşen hiç gösterilmez.
 */
export function TopFeatures({ items, type }: Props) {
  const titleId = useId()
  const signed = items.some((item) => item.importance < 0)
  const max = Math.max(...items.map((item) => Math.abs(item.importance)), 1e-9)
  const shown = items.slice(0, 6)

  return (
    <section aria-labelledby={titleId}>
      <h3 id={titleId} className="text-[15px] font-semibold text-ink">
        {TITLES[type ?? 'none']}
      </h3>
      {type === 'global' ? (
        <p className="mt-1 text-sm text-ink-3">Bu liste bu bağlantıya özgü değildir; modelin tüm veride hangi özelliklere ağırlık verdiğini gösterir.</p>
      ) : null}
      {signed ? (
        <p className="mt-1 text-sm text-ink-3">Sağa uzanan çubuklar sonucu zararlı sınıfa, sola uzananlar normal sınıfa doğru iter.</p>
      ) : null}

      <ul className="mt-3 space-y-2.5">
        {shown.map((item) => {
          const width = (Math.abs(item.importance) / max) * (signed ? 50 : 100)
          const positive = item.importance >= 0
          return (
            <li key={item.name} className="grid grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)_3.5rem] items-center gap-3 text-sm">
              <span className="truncate text-ink-2" title={item.name}>
                {featureLabel(item.name)}
              </span>
              <span className="relative h-2 rounded-[2px] bg-paper" aria-hidden="true">
                {signed ? <span className="absolute inset-y-[-3px] left-1/2 w-px bg-rule-strong" /> : null}
                <span
                  className={`absolute inset-y-0 bg-accent ${positive ? 'rounded-r-[2px]' : 'rounded-l-[2px] opacity-55'}`}
                  style={
                    signed
                      ? positive
                        ? { left: '50%', width: `${width}%` }
                        : { right: '50%', width: `${width}%` }
                      : { left: 0, width: `${width}%` }
                  }
                />
              </span>
              <span className="tabular text-right text-ink">
                {signed && positive ? '+' : ''}
                {formatNumber(item.importance)}
              </span>
            </li>
          )
        })}
      </ul>
    </section>
  )
}
