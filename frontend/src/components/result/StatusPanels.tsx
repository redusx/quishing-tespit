import { forwardRef } from 'react'
import type { QrContent } from '../../lib/contentType'
import { InfoIcon, ResetIcon, Spinner, WarningIcon } from '../icons'
import { buttonQuiet, buttonSecondary, panel } from '../ui'

export function EmptyResult() {
  const steps = [
    { title: 'QR kod çözülür', body: 'Görsel tarayıcınızda okunur. Görselin kendisi hiçbir sunucuya gönderilmez.' },
    { title: 'Bağlantı modele gönderilir', body: 'Sunucuya yalnızca QR koddan çıkan metin gider. Bağlantı açılmaz ve ziyaret edilmez.' },
    { title: 'Risk ve gerekçe gösterilir', body: 'Model zararlı olma olasılığını ve kararını en çok etkileyen özellikleri döndürür.' },
  ]
  return (
    <section className={`${panel} px-5 py-6`} aria-labelledby="empty-result-title" data-testid="empty-result">
      <h2 id="empty-result-title" className="text-lg font-semibold text-ink">
        Sonuç burada görünecek
      </h2>
      <ol className="mt-5 space-y-5">
        {steps.map((step, index) => (
          <li key={step.title} className="grid grid-cols-[2rem_1fr] gap-3">
            <span className="tabular grid size-7 place-items-center rounded-[3px] border border-rule-strong text-sm font-semibold text-ink-2">
              {index + 1}
            </span>
            <div>
              <p className="font-semibold text-ink">{step.title}</p>
              <p className="mt-0.5 text-sm leading-relaxed text-ink-2">{step.body}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}

export type ProgressStep = { label: string; state: 'done' | 'active' | 'pending' }

export function ProgressPanel({ steps, detail }: { steps: ProgressStep[]; detail?: string }) {
  return (
    <section className={`${panel} px-5 py-6`} aria-busy="true" aria-live="polite" data-testid="progress-panel">
      <h2 className="text-lg font-semibold text-ink">Analiz ediliyor</h2>
      {detail ? <p className="url-text mt-2 text-sm text-ink-2">{detail}</p> : null}
      <ol className="mt-5 space-y-3">
        {steps.map((step) => (
          <li key={step.label} className="flex items-center gap-3 text-[15px]">
            <span className="grid size-5 place-items-center" aria-hidden="true">
              {step.state === 'active' ? <Spinner /> : null}
              {step.state === 'done' ? <span className="size-3 rounded-[2px] bg-accent" /> : null}
              {step.state === 'pending' ? <span className="size-3 rounded-[2px] border border-rule-strong" /> : null}
            </span>
            <span className={step.state === 'pending' ? 'text-ink-3' : 'text-ink'}>
              {step.label}
              <span className="sr-only">
                {step.state === 'done' ? ' (tamamlandı)' : step.state === 'active' ? ' (sürüyor)' : ' (bekliyor)'}
              </span>
            </span>
          </li>
        ))}
      </ol>
    </section>
  )
}

export interface UiError {
  title: string
  message: string
  hint?: string
  retryable: boolean
}

interface ErrorPanelProps {
  error: UiError
  onRetry?: () => void
  onReset: () => void
}

export const ErrorPanel = forwardRef<HTMLHeadingElement, ErrorPanelProps>(function ErrorPanel({ error, onRetry, onReset }, ref) {
  return (
    <section className={`${panel} border-rule-strong px-5 py-6`} role="alert" data-testid="error-panel">
      <div className="flex items-center gap-2.5 text-ink">
        <WarningIcon width={22} height={22} />
        <h2 ref={ref} tabIndex={-1} className="text-lg font-semibold focus:outline-none">
          {error.title}
        </h2>
      </div>
      <p className="mt-2 text-[15px] leading-relaxed text-ink-2">{error.message}</p>
      {error.hint ? <p className="mt-3 rounded-[4px] bg-paper px-4 py-3 text-sm leading-relaxed text-ink-2">{error.hint}</p> : null}
      <div className="mt-5 flex flex-wrap gap-3">
        {error.retryable && onRetry ? (
          <button type="button" className={buttonSecondary} onClick={onRetry}>
            Tekrar dene
          </button>
        ) : null}
        <button type="button" className={buttonQuiet} onClick={onReset}>
          <ResetIcon width={18} height={18} />
          Baştan başla
        </button>
      </div>
    </section>
  )
})

export const NonUrlPanel = forwardRef<HTMLHeadingElement, { content: QrContent; onReset: () => void }>(function NonUrlPanel(
  { content, onReset },
  ref,
) {
  return (
    <section className={`${panel} overflow-hidden`} data-testid="non-url-panel" data-content-type={content.type}>
      <header className="border-b border-rule bg-paper px-5 py-5">
        <div className="flex items-center gap-2.5 text-ink">
          <InfoIcon width={22} height={22} />
          <h2 ref={ref} tabIndex={-1} className="text-xl font-bold tracking-[-0.015em] focus:outline-none">
            Bu QR kod bir web bağlantısı içermiyor
          </h2>
        </div>
        <p className="mt-2 text-[15px] text-ink-2">
          İçerik türü: <strong className="font-semibold text-ink">{content.label}</strong>. Model yalnızca web bağlantılarını
          değerlendirir, bu içerik modele gönderilmedi.
        </p>
      </header>
      <div className="space-y-4 px-5 py-5">
        <div>
          <p className="text-sm text-ink-3">QR kodun içeriği</p>
          <pre className="url-text mt-1 max-h-48 overflow-auto whitespace-pre-wrap rounded-[4px] border border-rule bg-paper px-3 py-2 text-sm text-ink">
            {content.display}
          </pre>
        </div>
        <div className="rounded-[4px] border border-caution-line bg-caution-soft px-4 py-3 text-sm leading-relaxed text-ink">
          <p className="font-semibold text-caution">Genel uyarı (model değerlendirmesi değildir)</p>
          <p className="mt-1">{content.note}</p>
        </div>
      </div>
      <footer className="border-t border-rule px-5 py-3">
        <button type="button" className={buttonQuiet} onClick={onReset}>
          <ResetIcon width={18} height={18} />
          Yeni analiz
        </button>
      </footer>
    </section>
  )
})

interface MultiQrProps {
  items: QrContent[]
  onChoose: (item: QrContent) => void
  onReset: () => void
}

export const MultiQrPanel = forwardRef<HTMLHeadingElement, MultiQrProps>(function MultiQrPanel({ items, onChoose, onReset }, ref) {
  return (
    <section className={`${panel} px-5 py-6`} data-testid="multi-qr-panel">
      <h2 ref={ref} tabIndex={-1} className="text-lg font-semibold text-ink focus:outline-none">
        Görselde {items.length} QR kod bulundu
      </h2>
      <p className="mt-2 text-[15px] leading-relaxed text-ink-2">
        Saldırganlar bazen zararlı bir QR kodu meşru bir kodun yanına veya içine yerleştirir. Her birini ayrı ayrı analiz edin.
      </p>
      <ul className="mt-5 divide-y divide-rule border-y border-rule">
        {items.map((item, index) => (
          <li key={`${index}-${item.raw}`} className="flex flex-col gap-2 py-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="min-w-0">
              <p className="text-sm text-ink-3">
                {index + 1}. kod, {item.label.toLocaleLowerCase('tr-TR')}
              </p>
              <p className="url-text truncate text-sm text-ink" title={item.display}>
                {item.display}
              </p>
            </div>
            <button type="button" className={buttonSecondary} onClick={() => onChoose(item)}>
              {item.type === 'url' ? 'Analiz et' : 'İçeriği göster'}
            </button>
          </li>
        ))}
      </ul>
      <button type="button" className={`${buttonQuiet} mt-4`} onClick={onReset}>
        <ResetIcon width={18} height={18} />
        Baştan başla
      </button>
    </section>
  )
})
