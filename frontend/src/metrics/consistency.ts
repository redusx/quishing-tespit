import type { ConfusionMatrix, MetricsReport, ModelMetrics } from '../api/schemas'

export interface ConsistencyIssue {
  modelName: string
  metric: keyof ModelMetrics
  reported: number
  computed: number
}

/** Karmaşıklık matrisinden hesaplanan metrikler (pozitif sınıf: zararlı) */
export function metricsFromConfusion(cm: ConfusionMatrix): Omit<ModelMetrics, 'roc_auc'> {
  const { tn, fp, fn, tp } = cm
  const total = tn + fp + fn + tp
  const safe = (a: number, b: number) => (b === 0 ? 0 : a / b)
  const precision = safe(tp, tp + fp)
  const recall = safe(tp, tp + fn)
  return {
    accuracy: safe(tp + tn, total),
    precision,
    recall,
    f1: safe(2 * precision * recall, precision + recall),
    false_positive_rate: safe(fp, fp + tn),
  }
}

/**
 * Raporlanan metrikler karmaşıklık matrisiyle uyuşuyor mu?
 * Ekip sonuçları elle kopyalarken oluşabilecek hataları yakalamak içindir.
 */
export function checkConsistency(report: MetricsReport, tolerance = 0.002): ConsistencyIssue[] {
  const issues: ConsistencyIssue[] = []
  for (const model of report.models) {
    if (!model.confusion_matrix) continue
    const computed = metricsFromConfusion(model.confusion_matrix)
    for (const key of Object.keys(computed) as (keyof typeof computed)[]) {
      const reported = model.metrics[key]
      if (Math.abs(reported - computed[key]) > tolerance) {
        issues.push({ modelName: model.name, metric: key, reported, computed: computed[key] })
      }
    }
  }
  return issues
}
