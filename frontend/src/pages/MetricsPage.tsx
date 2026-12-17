import { useEffect, useId, useMemo, useRef, useState } from 'react'
import { fetchMetrics } from '../api/apiAnalyzer'
import { ApiError } from '../api/types'
import type { AppConfig } from '../config'
import { ConfusionMatrix } from '../charts/ConfusionMatrix'
import { FeatureImportanceChart, GroupedMetricsChart, RocChart, SingleMetricChart } from '../charts/MetricsCharts'
import { MetricsTable } from '../charts/MetricsTable'
import { BenchmarkTable } from '../charts/BenchmarkTable'
import { EvaluationsTable, GoalsTable, RealQrTable } from '../charts/ReportExtras'
import { METRIC_LABELS, seriesColor } from '../charts/chartTheme'
import { Spinner } from '../components/icons'
import { buttonQuiet, buttonSecondary } from '../components/ui'
import { featureLabel } from '../lib/featureLabels'
import { formatInteger, formatMetric, formatPercent } from '../lib/format'
import { checkConsistency } from '../metrics/consistency'
import { loadBundledDemoMetrics, loadMetricsFile, MetricsFileError, type LoadedMetrics } from '../metrics/metricsSource'

type State =
  | { kind: 'loading' }
  | { kind: 'ready'; data: LoadedMetrics }
  | { kind: 'unavailable'; message: string }
  | { kind: 'error'; message: string }

const ORIGIN_TEXT = {
  'bundled-demo': 'Uygulamayla gelen örnek dosya',
  api: 'Backend (GET /api/metrics)',
  file: 'Yüklenen dosya',
} as const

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

  const sourceControls = (
    <div className="flex flex-wrap items-center gap-x-5 gap-y-2">
      <button type="button" className={buttonSecondary} onClick={() => fileInput.current?.click()}>
        Sonuç dosyası yükle (JSON)
      </button>
      {/* Backend'den gerçek sonuç geldiyse sentetik demo verisine geçiş sunulmaz. */}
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
          <p className="mt-4 max-w-[60ch] text-[17px] leading-relaxed text-ink-2">
            Backend'de çalışan modelin test sonuçları. Pozitif sınıf zararlı bağlantılardır; veri kümesi ve
            değerlendirme ayrıntıları aşağıdaki notlarda yer alır.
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
  const [selectedId, setSelectedId] = useState(report.models[0].id)
  const selectorId = useId()
  const selectedIndex = Math.max(0, report.models.findIndex((m) => m.id === selectedId))
  const selected = report.models[selectedIndex]

  useEffect(() => setSelectedId(report.models[0].id), [report])

  const dataset = report.dataset
  return (
    <div className="space-y-12" data-testid="metrics-report" data-demo={report.is_demo}>
      {report.is_demo ? (
        <div role="note" className="demo-hatch rounded-[6px] border border-caution-line px-5 py-4" data-testid="demo-metrics-banner">
          <p className="font-semibold text-caution">Sentetik demo verisi</p>
          <p className="mt-1 max-w-[75ch] text-[15px] leading-relaxed text-ink">
            Bu sayılar arayüzü göstermek için uydurulmuştur ve gerçek bir deneyden elde edilmemiştir. Raporda veya sunumda
            gerçek sonuç olarak kullanmayın. Gerçek sonuçlar hazır olduğunda aynı biçimdeki JSON dosyasını yükleyin.
          </p>
        </div>
      ) : null}

      <section aria-label="Veri kaynağı ve test kümesi">
        <dl className="grid grid-cols-2 gap-x-8 gap-y-4 border-y border-rule py-5 text-sm sm:grid-cols-3 lg:grid-cols-6">
          <Fact label="Kaynak" value={data.origin === 'file' && data.fileName ? `${ORIGIN_TEXT.file}: ${data.fileName}` : ORIGIN_TEXT[data.origin]} wide />
          <Fact label="Rapor tarihi" value={report.generated_at} />
          <Fact label="Test kümesi" value={dataset?.test_size != null ? `${formatInteger(dataset.test_size)} örnek` : '—'} />
          <Fact label="Eğitim kümesi" value={dataset?.train_size != null ? `${formatInteger(dataset.train_size)} örnek` : '—'} />
          <Fact label="Zararlı oranı" value={dataset?.positive_ratio != null ? formatPercent(dataset.positive_ratio) : '—'} />
          <Fact label="Bölme yöntemi" value={dataset?.split_strategy ?? '—'} wide />
        </dl>
        {dataset?.description || report.notes ? (
          <p className="mt-3 max-w-[80ch] text-sm leading-relaxed text-ink-3">{[dataset?.description, report.notes].filter(Boolean).join(' ')}</p>
        ) : null}
        {issues.length > 0 ? (
          <div role="alert" className="mt-4 rounded-[4px] border border-caution-line bg-caution-soft px-4 py-3 text-sm text-ink">
            <p className="font-semibold text-caution">Tutarlılık uyarısı</p>
            <p className="mt-1">Raporlanan bazı metrikler karmaşıklık matrisinden hesaplananla uyuşmuyor:</p>
            <ul className="mt-1 list-disc pl-5">
              {issues.slice(0, 6).map((issue) => (
                <li key={`${issue.modelName}-${String(issue.metric)}`}>
                  {issue.modelName}, {METRIC_LABELS[issue.metric].long}: raporda {formatMetric(issue.reported)}, matristen{' '}
                  {formatMetric(issue.computed)}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </section>

      {report.benchmarks && report.benchmarks.length > 0 ? (
        <section aria-labelledby="literature-title">
          <h2 id="literature-title" className="text-xl font-semibold tracking-[-0.01em] text-ink">
            Literatürle karşılaştırma
          </h2>
          <p className="mt-1 max-w-[75ch] text-sm leading-relaxed text-ink-3">
            Aynı işi yapan yayımlanmış çalışmaların kullandığı veri setlerinde, onların bölme yöntemiyle ölçülen sonuçlar.
            Literatür satırları makalelerden alınmıştır; bizim satırlarımız backend/scripts/benchmark ile yeniden üretilebilir.
            Ayrıntı ve kaynaklar: docs/LITERATUR_KARSILASTIRMA.md.
          </p>
          <div className="mt-4 space-y-8">
            {report.benchmarks.map((b) => (
              <BenchmarkTable key={b.id} benchmark={b} />
            ))}
          </div>
        </section>
      ) : null}

      {report.goals && report.goals.length > 0 ? (
        <section aria-labelledby="goals-title">
          <h2 id="goals-title" className="text-xl font-semibold tracking-[-0.01em] text-ink">
            Bitirme hedefleri
          </h2>
          <p className="mt-1 max-w-[75ch] text-sm leading-relaxed text-ink-3">
            Önerilen kabul ölçütleri (docs/BITIRME_YOL_HARITASI.md) ve çalışan modelin bu ölçütlere göre durumu.
          </p>
          <div className="mt-4">
            <GoalsTable goals={report.goals} />
          </div>
        </section>
      ) : null}

      {report.real_qr_tests && report.real_qr_tests.length > 0 ? (
        <section aria-labelledby="real-qr-title">
          <h2 id="real-qr-title" className="text-xl font-semibold tracking-[-0.01em] text-ink">
            Gerçek QR testi
          </h2>
          <p className="mt-1 max-w-[75ch] text-sm leading-relaxed text-ink-3">
            Telefonla okutulmuş, zararsız olduğu bilinen QR kodlar. Skorlar sonuç dosyası üretilirken çalışan modelle yeniden
            hesaplanır. Bağlantılar açılmaz.
          </p>
          <div className="mt-4">
            <RealQrTable tests={report.real_qr_tests} />
          </div>
        </section>
      ) : null}

      <section aria-labelledby="table-title">
        <h2 id="table-title" className="text-xl font-semibold tracking-[-0.01em] text-ink">
          Özet tablo
        </h2>
        <div className="mt-4">
          <MetricsTable models={report.models} />
        </div>
      </section>

      <section aria-label="Metrik grafikleri" className="space-y-12">
        <GroupedMetricsChart models={report.models} />
        <div className="grid gap-12 lg:grid-cols-2">
          <SingleMetricChart
            models={report.models}
            metric="f1"
            title="F1 skoru"
            description="Kesinlik ve duyarlılığın dengesi. Sınıflar dengesizken doğruluktan daha güvenilir bir özettir."
          />
          <SingleMetricChart
            models={report.models}
            metric="false_positive_rate"
            title="Yanlış alarm oranı"
            description="Normal bağlantıların ne kadarının yanlışlıkla zararlı sayıldığı. Düşük olması kullanıcı güveni için kritiktir."
          />
        </div>
        <RocChart models={report.models} />
      </section>

      {report.evaluations && report.evaluations.length > 0 ? (
        <section aria-labelledby="evaluations-title">
          <h2 id="evaluations-title" className="text-xl font-semibold tracking-[-0.01em] text-ink">
            Çalışan modelin test kümeleri
          </h2>
          <p className="mt-1 max-w-[75ch] text-sm leading-relaxed text-ink-3">
            Aynı model, aynı eşikle farklı veri kümelerinde. Kümeler arasında fark büyükse model eğitim verisinin dışına iyi
            genellemiyor demektir.
          </p>
          <div className="mt-4">
            <EvaluationsTable evaluations={report.evaluations} />
          </div>
        </section>
      ) : null}

      <section aria-labelledby="detail-title" className="border-t border-rule pt-10">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <h2 id="detail-title" className="text-xl font-semibold tracking-[-0.01em] text-ink">
            Model ayrıntısı
          </h2>
          <div role="radiogroup" aria-labelledby={selectorId} className="flex flex-wrap gap-1 rounded-[6px] border border-rule bg-surface p-1">
            <span id={selectorId} className="sr-only">
              Model seçin
            </span>
            {report.models.map((model, index) => {
              const active = model.id === selected.id
              return (
                <button
                  key={model.id}
                  type="button"
                  role="radio"
                  aria-checked={active}
                  onClick={() => setSelectedId(model.id)}
                  className={`inline-flex min-h-9 items-center gap-2 rounded-[4px] px-3 text-sm font-semibold transition-colors ${
                    active ? 'bg-ink text-white' : 'text-ink-2 hover:bg-paper'
                  }`}
                >
                  <span aria-hidden="true" className="size-2 rounded-[1px]" style={{ backgroundColor: seriesColor(index) }} />
                  {model.name}
                </button>
              )
            })}
          </div>
        </div>

        <div className="mt-8 grid gap-12 lg:grid-cols-2">
          <figure className="min-w-0">
            <figcaption>
              <h3 className="text-[15px] font-semibold text-ink">Karmaşıklık matrisi</h3>
              <p className="mt-1 text-sm leading-relaxed text-ink-3">
                Satırlar gerçek sınıfı, sütunlar modelin tahminini gösterir. Yüzdeler satır içindeki orandır.
              </p>
            </figcaption>
            <div className="mt-4">
              {selected.confusion_matrix ? (
                <ConfusionMatrix matrix={selected.confusion_matrix} modelName={selected.name} />
              ) : (
                <p className="text-sm text-ink-3">Bu model için karmaşıklık matrisi verisi yok.</p>
              )}
            </div>
          </figure>
          <figure className="min-w-0">
            <figcaption>
              <h3 className="text-[15px] font-semibold text-ink">Özellik önemi</h3>
              <p className="mt-1 text-sm leading-relaxed text-ink-3">
                Modelin kararlarında en çok ağırlık verdiği 10 özellik. Ölçek modele göre değişir; modeller arasında doğrudan
                karşılaştırılmamalıdır.
              </p>
            </figcaption>
            <div className="mt-4">
              <FeatureImportanceChart model={selected} labelFor={featureLabel} />
            </div>
          </figure>
        </div>
      </section>
    </div>
  )
}

function Fact({ label, value, wide = false }: { label: string; value: string; wide?: boolean }) {
  return (
    <div className={wide ? 'col-span-2 sm:col-span-1' : ''}>
      <dt className="text-ink-3">{label}</dt>
      <dd className="mt-0.5 font-medium text-ink">{value}</dd>
    </div>
  )
}
