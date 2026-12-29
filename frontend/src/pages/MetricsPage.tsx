import { useEffect, useMemo, useRef, useState } from 'react'
import { fetchMetrics } from '../api/apiAnalyzer'
import { ApiError } from '../api/types'
import type { AppConfig } from '../config'
import { ConfusionMatrix } from '../charts/ConfusionMatrix'
import { METRIC_LABELS } from '../charts/chartTheme'
import { comparisonsOf, ModelComparison } from '../charts/ModelComparison'
import { ModelSummary } from '../charts/ModelSummary'
import { Spinner } from '../components/icons'
import { buttonQuiet, buttonSecondary } from '../components/ui'
import { formatMetric } from '../lib/format'
import { checkConsistency } from '../metrics/consistency'
import { loadBundledDemoMetrics, loadMetricsFile, MetricsFileError, type LoadedMetrics } from '../metrics/metricsSource'

type State =
  | { kind: 'loading' }
  | { kind: 'ready'; data: LoadedMetrics }
  | { kind: 'unavailable'; message: string }
  | { kind: 'error'; message: string }

const SECTION_TITLE = 'text-[1.75rem] font-bold leading-tight tracking-[-0.02em] text-ink'
const SECTION_TEXT = 'mt-3 max-w-[70ch] text-lg leading-relaxed text-ink-2'

export function MetricsPage({ config }: { config: AppConfig }) {
  const [state, setState] = useState<State>({ kind: 'loading' })
  const [fileError, setFileError] = useState<string | null>(null)
  const fileInput = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (config.apiMode === 'demo') {
      setState({ kind: 'ready', data: loadBundledDemoMetrics() })
      return
    }
    const controller = new AbortController()
    fetchMetrics({ baseUrl: config.apiBaseUrl, timeoutMs: config.apiTimeoutMs }, controller.signal)
      .then((report) => setState({ kind: 'ready', data: { report, origin: 'api' } }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        if (error instanceof ApiError && error.status === 404) {
          setState({ kind: 'unavailable', message: 'Backend henüz deney sonucu yayınlamıyor (metrics/experiment_results.json yok).' })
        } else {
          setState({ kind: 'error', message: error instanceof Error ? error.message : String(error) })
        }
      })
    return () => controller.abort()
  }, [config.apiMode, config.apiBaseUrl, config.apiTimeoutMs])

  const onFile = async (file: File) => {
    setFileError(null)
    try {
      setState({ kind: 'ready', data: await loadMetricsFile(file) })
    } catch (error) {
      setFileError(error instanceof MetricsFileError ? error.message : 'Dosya okunamadı.')
    }
  }

  // Sunucudan gerçek sonuç geldiyse dosya yükleme ve örnek veri düğmelerine gerek yok.
  const sourceControls = state.kind === 'loading' || (state.kind === 'ready' && state.data.origin === 'api') ? null : (
    <div className="flex flex-wrap items-center gap-x-5 gap-y-2">
      <button type="button" className={buttonSecondary} onClick={() => fileInput.current?.click()}>
        Sonuç dosyası yükle (JSON)
      </button>
      {state.kind !== 'ready' || state.data.origin === 'file' ? (
        <button type="button" className={buttonQuiet} onClick={() => setState({ kind: 'ready', data: loadBundledDemoMetrics() })}>
          Örnek demo verisini göster
        </button>
      ) : null}
      <input
        ref={fileInput}
        type="file"
        accept="application/json,.json"
        className="sr-only"
        tabIndex={-1}
        aria-label="Deney sonuçları JSON dosyası"
        data-testid="metrics-file-input"
        onChange={(event) => {
          const file = event.target.files?.[0]
          event.target.value = ''
          if (file) void onFile(file)
        }}
      />
    </div>
  )

  return (
    <div>
      <header className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="text-[2rem] font-bold leading-[1.08] tracking-[-0.025em] text-ink sm:text-display">Model performansı</h1>
          <p className="mt-4 max-w-[60ch] text-xl leading-relaxed text-ink-2">
            Sitede çalışan modelin test sonuçları ve diğer modellerle karşılaştırması.
          </p>
        </div>
        {sourceControls}
      </header>
      {fileError ? (
        <p role="alert" className="mt-4 text-sm font-medium text-danger">
          {fileError}
        </p>
      ) : null}

      <div className="mt-10">
        {state.kind === 'loading' ? (
          <p className="inline-flex items-center gap-2 text-ink-2">
            <Spinner /> Deney sonuçları yükleniyor
          </p>
        ) : null}
        {state.kind === 'unavailable' ? (
          <Notice title="Henüz gerçek deney sonucu yok" body={`${state.message} Model ekibi sonuç dosyasını hazırladığında burada görünecek. Bu arada bir JSON dosyası yükleyebilir veya örnek demo verisine bakabilirsiniz.`} />
        ) : null}
        {state.kind === 'error' ? <Notice title="Deney sonuçları alınamadı" body={state.message} /> : null}
        {state.kind === 'ready' ? <MetricsReportView data={state.data} /> : null}
      </div>
    </div>
  )
}

function Notice({ title, body }: { title: string; body: string }) {
  return (
    <section className="max-w-2xl rounded-[10px] border border-rule bg-surface px-5 py-6">
      <h2 className="text-lg font-semibold text-ink">{title}</h2>
      <p className="mt-2 leading-relaxed text-ink-2">{body}</p>
    </section>
  )
}

function MetricsReportView({ data }: { data: LoadedMetrics }) {
  const { report } = data
  const issues = useMemo(() => checkConsistency(report), [report])
  const comparisons = useMemo(() => comparisonsOf(report), [report])
  const model = report.models[0]
  const benchmark = report.benchmarks?.[0]

  return (
    <div className="space-y-16" data-testid="metrics-report" data-demo={report.is_demo}>
      {report.is_demo ? (
        <div role="note" className="demo-hatch rounded-[6px] border border-caution-line px-5 py-4" data-testid="demo-metrics-banner">
          <p className="text-lg font-semibold text-caution">Sentetik demo verisi</p>
          <p className="mt-1 max-w-[75ch] text-[17px] leading-relaxed text-ink">
            Bu sayılar arayüzü göstermek için uydurulmuştur ve gerçek bir deneyden elde edilmemiştir. Raporda veya sunumda
            gerçek sonuç olarak kullanmayın.
          </p>
        </div>
      ) : null}

      <section aria-labelledby="summary-title">
        <h2 id="summary-title" className={SECTION_TITLE}>
          Test sonucu
        </h2>
        {data.origin === 'file' ? <p className={SECTION_TEXT}>Yüklenen dosya: {data.fileName}</p> : null}
        <div className="mt-6">
          <ModelSummary model={model} testSize={report.dataset?.test_size} />
        </div>
        {issues.length > 0 ? (
          <div role="alert" className="mt-4 rounded-[6px] border border-caution-line bg-caution-soft px-5 py-4 text-[17px] text-ink">
            <p className="font-semibold text-caution">Tutarlılık uyarısı</p>
            <p className="mt-1">Raporlanan bazı metrikler karmaşıklık matrisinden hesaplananla uyuşmuyor:</p>
            <ul className="mt-1 list-disc pl-5">
              {issues.slice(0, 6).map((issue) => (
                <li key={`${issue.modelName}-${String(issue.metric)}`}>
                  {issue.modelName}, {METRIC_LABELS[issue.metric]}: raporda {formatMetric(issue.reported)}, matristen{' '}
                  {formatMetric(issue.computed)}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </section>

      {comparisons.length > 0 ? (
        <section aria-labelledby="comparison-title" data-testid="model-comparison">
          <h2 id="comparison-title" className={SECTION_TITLE}>
            Doğruluk karşılaştırması
          </h2>
          {benchmark ? (
            <p className={SECTION_TEXT}>
              Bütün modeller aynı açık veri setinde ölçüldü: {benchmark.name}. {model.name} da burada bu veriyle eğitildi, bu yüzden
              doğruluğu yukarıdaki test sonucundan farklıdır.
            </p>
          ) : null}
          <div className={`mt-6 grid gap-4 ${comparisons.length > 1 ? 'lg:grid-cols-2' : ''}`}>
            {comparisons.map((comparison) => (
              <ModelComparison key={comparison.id} comparison={comparison} />
            ))}
          </div>
          {benchmark ? (
            <p className={SECTION_TEXT}>
              Literatürdeki modeller QR kodun görüntüsüne bakar. {model.name} kodu çözer ve içindeki adrese bakar.
            </p>
          ) : null}
        </section>
      ) : null}

      {model.confusion_matrix ? (
        <section aria-labelledby="matrix-title">
          <h2 id="matrix-title" className={SECTION_TITLE}>
            Karmaşıklık matrisi
          </h2>
          <p className={SECTION_TEXT}>{model.name} test adreslerinde ne karar verdi? Yüzdeler satır içindeki orandır.</p>
          <div className="mt-6 max-w-4xl">
            <ConfusionMatrix matrix={model.confusion_matrix} modelName={model.name} />
          </div>
        </section>
      ) : null}
    </div>
  )
}
