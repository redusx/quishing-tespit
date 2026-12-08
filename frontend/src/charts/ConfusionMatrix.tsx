import type { ConfusionMatrix as Matrix } from '../api/schemas'
import { formatInteger, formatPercent } from '../lib/format'
import { SEQUENTIAL_BLUE } from './chartTheme'

function cellColor(value: number, max: number): { bg: string; fg: string } {
  const ratio = max === 0 ? 0 : value / max
  const step = Math.min(SEQUENTIAL_BLUE.length - 1, Math.floor(ratio * SEQUENTIAL_BLUE.length))
  // Açık tonlarda koyu, koyu tonlarda beyaz yazı
  return { bg: SEQUENTIAL_BLUE[step], fg: step >= 3 ? '#ffffff' : '#15202b' }
}

/**
 * 2x2 karmaşıklık matrisi. Satırlar gerçek sınıf, sütunlar model tahmini.
 * Hücre rengi sayıyla koyulaşır; yüzde, o satırdaki (gerçek sınıftaki) oranı gösterir.
 */
export function ConfusionMatrix({ matrix, modelName }: { matrix: Matrix; modelName: string }) {
  const { tn, fp, fn, tp } = matrix
  const max = Math.max(tn, fp, fn, tp)
  const rows = [
    { label: 'Normal', cells: [{ value: tn, name: 'Doğru negatif' }, { value: fp, name: 'Yanlış alarm' }] },
    { label: 'Zararlı', cells: [{ value: fn, name: 'Kaçırılan' }, { value: tp, name: 'Doğru tespit' }] },
  ]

  return (
    <div>
      <table className="w-full table-fixed border-separate border-spacing-[3px] text-sm" data-testid="confusion-matrix">
        <caption className="sr-only">{modelName} karmaşıklık matrisi. Satırlar gerçek sınıf, sütunlar tahmin.</caption>
        <thead>
          <tr>
            <th scope="col" className="w-[5.5rem] pb-1 text-left text-xs font-medium text-ink-3">
              Gerçek ↓ Tahmin →
            </th>
            <th scope="col" className="pb-1 text-center font-semibold text-ink-2">
              Normal
            </th>
            <th scope="col" className="pb-1 text-center font-semibold text-ink-2">
              Zararlı
            </th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => {
            const rowTotal = row.cells[0].value + row.cells[1].value
            return (
              <tr key={row.label}>
                <th scope="row" className="pr-2 text-left font-semibold text-ink-2">
                  {row.label}
                </th>
                {row.cells.map((cell) => {
                  const color = cellColor(cell.value, max)
                  return (
                    <td
                      key={cell.name}
                      className="h-24 rounded-[4px] px-2 text-center align-middle"
                      style={{ backgroundColor: color.bg, color: color.fg }}
                      title={`${cell.name}: ${formatInteger(cell.value)}`}
                    >
                      <span className="block text-xl font-bold leading-tight">{formatInteger(cell.value)}</span>
                      <span className="tabular block text-xs opacity-90">{formatPercent(rowTotal === 0 ? 0 : cell.value / rowTotal)}</span>
                      <span className="mt-0.5 block text-xs">{cell.name}</span>
                    </td>
                  )
                })}
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}
