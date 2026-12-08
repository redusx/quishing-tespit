import { forwardRef, useState, type ReactNode } from 'react'
import type { AnalysisResult, InputOrigin } from '../../api/types'
import { formatDateTime } from '../../lib/format'
import { CheckIcon, CopyIcon, QuestionIcon, ResetIcon, WarningIcon } from '../icons'
import { buttonQuiet, panel } from '../ui'
import { FeatureTable } from './FeatureTable'
import { ProbabilityMeter } from './ProbabilityMeter'
import { TopFeatures } from './TopFeatures'
import { UrlAnatomy } from './UrlAnatomy'
import { VERDICT_STYLES } from './verdictStyles'

const ORIGIN_LABELS: Record<InputOrigin, string> = {
  'qr-image': 'QR görseli',
  camera: 'Kamera',
  manual: 'Elle girildi',
}

const VERDICT_ICONS = {
  malicious: WarningIcon,
  benign: CheckIcon,
  uncertain: QuestionIcon,
}

interface Props {
  result: AnalysisResult
  onReset?: () => void
  resetLabel?: string
  extraAction?: ReactNode
}

export const ResultPanel = forwardRef<HTMLHeadingElement, Props>(function ResultPanel(
  { result, onReset, resetLabel = 'Yeni analiz', extraAction },
  headingRef,
) {
  const style = VERDICT_STYLES[result.verdict]
  const Icon = VERDICT_ICONS[result.verdict]
  const isDemo = result.source === 'demo'
  const [copied, setCopied] = useState(false)

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(result.url.href)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 2000)
    } catch {
      setCopied(false)
    }
  }

  return (
    <article
      className={`${panel} overflow-hidden`}
      data-testid="result-panel"
      data-verdict={result.verdict}
      data-source={result.source}
      aria-labelledby={`result-title-${result.id}`}
    >
      {isDemo ? (
        <p className="demo-hatch border-b border-caution-line px-5 py-2 text-sm font-semibold text-caution" data-testid="demo-result-label">
          Demo sonucu: model tarafından üretilmedi
        </p>
      ) : null}

      <header className={`border-b px-5 pb-5 pt-5 ${style.band}`}>
        <div className={`flex items-center gap-2.5 ${style.text}`}>
          <Icon width={24} height={24} />
          <h2
            id={`result-title-${result.id}`}
            ref={headingRef}
            tabIndex={-1}
            className="text-2xl font-bold tracking-[-0.02em] focus:outline-none"
            data-testid="verdict-title"
          >
            {style.title}
          </h2>
        </div>
        <p className="mt-2 text-[15px] leading-relaxed text-ink-2">{style.description}</p>
        <div className="mt-5">
          <ProbabilityMeter probability={result.maliciousProbability} threshold={result.threshold} verdict={result.verdict} />
        </div>
      </header>

      <div className="space-y-6 px-5 py-5">
        <section aria-label="Analiz edilen bağlantı">
          <UrlAnatomy url={result.url} />
        </section>

        <dl className="grid grid-cols-2 gap-x-6 gap-y-3 border-t border-rule pt-5 text-sm">
          <div>
            <dt className="text-ink-3">Model</dt>
            <dd className="mt-0.5 font-semibold text-ink" data-testid="model-name">
              {result.model.name}
            </dd>
          </div>
          <div>
            <dt className="text-ink-3">Sürüm</dt>
            <dd className="mt-0.5 text-ink">{result.model.version}</dd>
          </div>
          <div>
            <dt className="text-ink-3">Kaynak</dt>
            <dd className="mt-0.5 text-ink">{isDemo ? 'Demo kuralları' : 'Model API’si'}</dd>
          </div>
          <div>
            <dt className="text-ink-3">Girdi</dt>
            <dd className="mt-0.5 text-ink">
              {ORIGIN_LABELS[result.origin]}, {formatDateTime(result.analyzedAt)}
            </dd>
          </div>
        </dl>

        {result.topFeatures ? (
          <div className="border-t border-rule pt-5">
            <TopFeatures items={result.topFeatures} type={result.explanationType} />
          </div>
        ) : (
          <p className="border-t border-rule pt-5 text-sm text-ink-3">Model bu tahmin için bir açıklama döndürmedi.</p>
        )}

        {Object.keys(result.features).length > 0 ? (
          <div className="border-t border-rule pt-3">
            <FeatureTable features={result.features} />
          </div>
        ) : null}

        <p className="rounded-[4px] bg-paper px-4 py-3 text-sm leading-relaxed text-ink-2" data-testid="result-disclaimer">
          {isDemo
            ? 'Bu bir demo yanıtıdır. Bir makine öğrenmesi modeli tarafından üretilmedi; arayüzü denemek için basit kurallarla oluşturuldu.'
            : 'Bu sonuç bir makine öğrenmesi modelinin tahminidir ve kesin bir güvenlik garantisi değildir. Emin değilseniz bağlantıyı açmayın; kurumun sitesine adresi kendiniz yazarak gidin.'}
        </p>
      </div>

      <footer className="flex flex-wrap items-center gap-x-5 gap-y-2 border-t border-rule px-5 py-3">
        <button type="button" className={buttonQuiet} onClick={copy}>
          <CopyIcon width={18} height={18} />
          {copied ? 'Kopyalandı' : 'Bağlantıyı kopyala'}
        </button>
        {onReset ? (
          <button type="button" className={buttonQuiet} onClick={onReset}>
            <ResetIcon width={18} height={18} />
            {resetLabel}
          </button>
        ) : null}
        {extraAction}
      </footer>
    </article>
  )
})
