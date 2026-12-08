import demoMetricsJson from '../demo/demoMetrics.json'
import { describeIssues, metricsReportSchema, type MetricsReport } from '../api/schemas'

export type MetricsOrigin = 'bundled-demo' | 'api' | 'file'

export interface LoadedMetrics {
  report: MetricsReport
  origin: MetricsOrigin
  fileName?: string
}

export class MetricsFileError extends Error {
  constructor(message: string) {
    super(message)
    this.name = 'MetricsFileError'
  }
}

/** Uygulamayla gelen sentetik demo verisi. is_demo her zaman true'dur. */
export function loadBundledDemoMetrics(): LoadedMetrics {
  const report = metricsReportSchema.parse(demoMetricsJson)
  return { report: { ...report, is_demo: true }, origin: 'bundled-demo' }
}

export const MAX_METRICS_FILE_BYTES = 2 * 1024 * 1024

async function readFileText(file: Blob): Promise<string> {
  if (typeof file.text === 'function') return file.text()
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(String(reader.result ?? ''))
    reader.onerror = () => reject(reader.error ?? new Error('Dosya okunamadı.'))
    reader.readAsText(file)
  })
}

/** Kullanıcının seçtiği deney sonuçları JSON dosyasını okur ve doğrular. */
export async function loadMetricsFile(file: File): Promise<LoadedMetrics> {
  if (file.size > MAX_METRICS_FILE_BYTES) throw new MetricsFileError('Dosya 2 MB sınırını aşıyor.')
  const text = await readFileText(file)
  let json: unknown
  try {
    json = JSON.parse(text)
  } catch {
    throw new MetricsFileError('Dosya geçerli bir JSON değil.')
  }
  const parsed = metricsReportSchema.safeParse(json)
  if (!parsed.success) {
    throw new MetricsFileError(`Dosya beklenen yapıda değil: ${describeIssues(parsed.error)}`)
  }
  return { report: parsed.data, origin: 'file', fileName: file.name }
}
