import type { EvaluationSet, Goal, RealQrTest } from '../api/schemas'
import { formatInteger, formatMetric, formatPercent } from '../lib/format'

const tableWrap = '-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0'
const th = 'py-2.5 font-medium'
const row = 'border-b border-rule last:border-0'

function Status({ met }: { met: boolean | null | undefined }) {
  if (met === true)
    return <span className="inline-flex items-center gap-1 rounded-[3px] bg-safe-soft px-1.5 py-0.5 text-xs font-semibold text-safe">✓ Karşılandı</span>
  if (met === false)
    return <span className="inline-flex items-center gap-1 rounded-[3px] bg-danger-soft px-1.5 py-0.5 text-xs font-semibold text-danger">✗ Karşılanmadı</span>
  return <span className="inline-flex items-center gap-1 rounded-[3px] bg-caution-soft px-1.5 py-0.5 text-xs font-semibold text-caution">? Ölçülemedi</span>
}

/** Bitirme kabul ölçütleri ve çalışan modelin durumu */
export function GoalsTable({ goals }: { goals: Goal[] }) {
  const met = goals.filter((g) => g.met === true).length
  return (
    <div>
      <p className="text-[15px] text-ink-2" data-testid="goals-summary">
        <span className={`text-2xl font-bold ${met === goals.length ? 'text-safe' : 'text-danger'}`}>
          {met}/{goals.length}
        </span>{' '}
        hedef karşılandı.
      </p>
      <div className={`${tableWrap} mt-3`}>
        <table className="w-full min-w-[40rem] text-[15px]" data-testid="goals-table">
          <caption className="sr-only">Bitirme kabul ölçütleri, hedef değerler ve çalışan modelin sonucu</caption>
          <thead>
            <tr className="border-b border-rule-strong text-left text-sm text-ink-3">
              <th scope="col" className={`${th} pr-4`}>Ölçüt</th>
              <th scope="col" className={`${th} pr-4`}>Hedef</th>
              <th scope="col" className={`${th} pr-4`}>Sonuç</th>
              <th scope="col" className={th}>Durum</th>
            </tr>
          </thead>
          <tbody>
            {goals.map((g) => (
              <tr key={g.name} className={row}>
                <th scope="row" className="py-3 pr-4 text-left font-semibold text-ink">
                  {g.name}
                  {g.note ? <span className="mt-0.5 block text-xs font-normal text-ink-3">{g.note}</span> : null}
                </th>
                <td className="py-3 pr-4 text-ink-2">{g.target}</td>
                <td className="tabular py-3 pr-4 text-ink">{g.actual}</td>
                <td className="py-3 whitespace-nowrap">
                  <Status met={g.met} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

/** Aynı modelin farklı test kümelerindeki sonuçları */
export function EvaluationsTable({ evaluations }: { evaluations: EvaluationSet[] }) {
  return (
    <div className={tableWrap}>
      <table className="w-full min-w-[44rem] text-[15px]" data-testid="evaluations-table">
        <caption className="sr-only">Çalışan modelin farklı test kümelerindeki yakalama ve yanlış alarm oranları</caption>
        <thead>
          <tr className="border-b border-rule-strong text-left text-sm text-ink-3">
            <th scope="col" className={`${th} pr-4`}>Test kümesi</th>
            <th scope="col" className={`${th} pl-3 text-right`}>Örnek</th>
            <th scope="col" className={`${th} pl-3 text-right`}>
              Yakalama
              <span className="block text-xs">yüksek daha iyi</span>
            </th>
            <th scope="col" className={`${th} pl-3 text-right`}>
              Yanlış alarm
              <span className="block text-xs">düşük daha iyi</span>
            </th>
            <th scope="col" className={`${th} pl-3 text-right`}>ROC-AUC</th>
            <th scope="col" className={`${th} pl-3 text-right`}>ECE</th>
          </tr>
        </thead>
        <tbody>
          {evaluations.map((e) => (
            <tr key={e.id} className={row}>
              <th scope="row" className="py-3 pr-4 text-left font-semibold text-ink">
                {e.name}
                {e.description ? <span className="mt-0.5 block max-w-[28rem] text-xs font-normal text-ink-3">{e.description}</span> : null}
              </th>
              <td className="tabular py-3 pl-3 text-right text-ink-2">{formatInteger(e.n)}</td>
              <td className="tabular py-3 pl-3 text-right text-ink">
                {formatPercent(e.recall)}
                <span className="block text-xs text-ink-3">
                  {formatInteger(e.tp)}/{formatInteger(e.tp + e.fn)}
                </span>
              </td>
              <td className="tabular py-3 pl-3 text-right text-ink">
                {formatPercent(e.false_positive_rate)}
                <span className="block text-xs text-ink-3">
                  {formatInteger(e.fp)}/{formatInteger(e.fp + e.tn)}
                </span>
              </td>
              <td className="tabular py-3 pl-3 text-right text-ink-2">{formatMetric(e.roc_auc)}</td>
              <td className="tabular py-3 pl-3 text-right text-ink-2">{formatMetric(e.ece)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

const VERDICT = {
  malicious: { text: 'Zararlı', cls: 'text-danger' },
  benign: { text: 'Eşik altı', cls: 'text-safe' },
  uncertain: { text: 'Belirsiz', cls: 'text-caution' },
} as const

/** Telefonla okutulmuş gerçek QR kodların çalışan modeldeki sonucu */
export function RealQrTable({ tests }: { tests: RealQrTest[] }) {
  const wrong = tests.filter((t) => !t.correct).length
  return (
    <div>
      <p className="text-[15px] text-ink-2" data-testid="real-qr-summary">
        <span className={`text-2xl font-bold ${wrong === 0 ? 'text-safe' : 'text-danger'}`}>
          {tests.length - wrong}/{tests.length}
        </span>{' '}
        QR doğru sonuçlandı.
      </p>
      <div className={`${tableWrap} mt-3`}>
        <table className="w-full text-sm sm:min-w-[40rem] sm:text-[15px]" data-testid="real-qr-table">
          <caption className="sr-only">Gerçek QR kodların beklenen sonucu, model skoru ve kararı</caption>
          <thead>
            <tr className="border-b border-rule-strong text-left text-sm text-ink-3">
              <th scope="col" className={`${th} pr-4`}>QR kaynağı</th>
              <th scope="col" className={`${th} hidden pr-4 sm:table-cell`}>Beklenen</th>
              <th scope="col" className={`${th} pl-3 text-right`}>Skor</th>
              <th scope="col" className={`${th} pl-3`}>Model kararı</th>
              <th scope="col" className={`${th} pl-3`}>Sonuç</th>
            </tr>
          </thead>
          <tbody>
            {tests.map((t) => (
              <tr key={t.url} className={row}>
                <th scope="row" className="py-3 pr-3 text-left font-semibold text-ink sm:pr-4">
                  {t.source}
                  <span className="mt-0.5 block font-mono text-xs font-normal break-all text-ink-3">{t.url}</span>
                </th>
                <td className="hidden py-3 pr-4 text-ink-2 sm:table-cell">{t.expected === 'normal' ? 'Normal' : 'Zararlı'}</td>
                <td className="tabular py-3 pl-3 text-right text-ink">{formatMetric(t.score)}</td>
                <td className={`py-3 pl-3 font-semibold ${VERDICT[t.prediction].cls}`}>{VERDICT[t.prediction].text}</td>
                <td className="py-3 pl-3 whitespace-nowrap">
                  {t.correct ? (
                    <span className="rounded-[3px] bg-safe-soft px-1.5 py-0.5 text-xs font-semibold text-safe">✓ Doğru</span>
                  ) : (
                    <span className="rounded-[3px] bg-danger-soft px-1.5 py-0.5 text-xs font-semibold text-danger">
                      {t.expected === 'normal' ? '✗ Yanlış alarm' : '✗ Kaçırıldı'}
                    </span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
