import type { ConfusionMatrix as Matrix } from '../api/schemas'
import { formatInteger, formatPercentFixed } from '../lib/format'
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
    { label: 'Normal adres', cells: [{ value: tn, name: 'Doğru karar' }, { value: fp, name: 'Yanlış alarm' }] },
    { label: 'Zararlı adres', cells: [{ value: fn, name: 'Kaçırılan' }, { value: tp, name: 'Yakalanan' }] },
  ]

  return (
    <div>
      <table className="w-full table-fixed border-separate border-spacing-1 text-lg" data-testid="confusion-matrix">
        <caption className="sr-only">{modelName} karmaşıklık matrisi. Satırlar gerçek sınıf, sütunlar tahmin.</caption>
        <thead>
          <tr>
            <th scope="col" className="w-24 pb-2 text-left text-base font-medium text-ink-2 sm:w-40">
              <span className="sr-only">Gerçek sınıf</span>
            </th>
            <th scope="col" className="pb-2 text-center font-semibold text-ink">
              “Normal” dedi
            </th>
            <th scope="col" className="pb-2 text-center font-semibold text-ink">
              “Zararlı” dedi
            </th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => {
            const rowTotal = row.cells[0].value + row.cells[1].value
            return (
              <tr key={row.label}>
                <th scope="row" className="pr-2 text-left font-semibold text-ink">
                  {row.label}
                </th>
                {row.cells.map((cell) => {
                  const color = cellColor(cell.value, max)
                  return (
                    <td
                      key={cell.name}
                      className="h-32 rounded-[6px] px-2 text-center align-middle"
                      style={{ backgroundColor: color.bg, color: color.fg }}
                      title={`${cell.name}: ${formatInteger(cell.value)}`}
                    >
                      <span className="block text-[2rem] font-extrabold leading-tight tracking-[-0.02em]">{formatInteger(cell.value)}</span>
                      <span className="block text-base font-medium sm:text-lg">{cell.name}</span>
                      <span className="block text-base">{formatPercentFixed(rowTotal === 0 ? 0 : cell.value / rowTotal)}</span>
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
