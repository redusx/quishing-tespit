import { z } from 'zod'

/**
 * Backend API sözleşmesi. Ayrıntılı açıklama: docs/API_SOZLESMESI.md
 *
 * Backend'den gelen her yanıt bu şemalarla doğrulanır. Model ekibi yanıt
 * yapısını değiştirirse yalnızca bu dosya ve gerekirse api/analyzer.ts içindeki toAnalysisResult güncellenir.
 */

const probability = z.number().min(0).max(1)

export const featureValueSchema = z.union([z.boolean(), z.number(), z.string(), z.null()])

export const topFeatureSchema = z.object({
  name: z.string().min(1),
  /** SHAP gibi yerel açıklamalarda işaretli olabilir: + zararlıya, - normale iter. */
  importance: z.number(),
})

export const analyzeResponseSchema = z.object({
  prediction: z.enum(['malicious', 'benign', 'uncertain']),
  malicious_probability: probability,
  threshold: probability.nullish(),
  model_name: z.string().min(1),
  model_version: z.string().min(1),
  features: z.record(z.string(), featureValueSchema).default({}),
  top_features: z.array(topFeatureSchema).nullish(),
  /** local: bu tahmine özgü açıklama (ör. SHAP). global: modelin genel özellik önemi. */
  explanation_type: z.enum(['local', 'global']).nullish(),
})

export type AnalyzeResponse = z.infer<typeof analyzeResponseSchema>
export type FeatureValue = z.infer<typeof featureValueSchema>

export const healthResponseSchema = z.object({
  status: z.string(),
  model_loaded: z.boolean(),
  model_name: z.string().nullish(),
  model_version: z.string().nullish(),
  metrics_available: z.boolean().optional(),
  model_error: z.string().nullish(),
})

export type HealthResponse = z.infer<typeof healthResponseSchema>

/** FastAPI hata gövdesi: {"detail": {"code": "...", "message": "..."}} veya {"detail": "..."} */
export const errorBodySchema = z.object({
  detail: z.union([
    z.object({ code: z.string(), message: z.string() }),
    z.string(),
    z.array(z.object({ msg: z.string() }).loose()),
  ]),
})

// ---------------------------------------------------------------------------
// Deney sonuçları (GET /api/metrics veya yüklenen JSON dosyası)
// ---------------------------------------------------------------------------

export const confusionMatrixSchema = z.object({
  tn: z.number().int().nonnegative(),
  fp: z.number().int().nonnegative(),
  fn: z.number().int().nonnegative(),
  tp: z.number().int().nonnegative(),
})

export const modelMetricsSchema = z.object({
  accuracy: probability,
  precision: probability,
  recall: probability,
  f1: probability,
  false_positive_rate: probability,
  roc_auc: probability.nullish(),
})

export const modelReportSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  metrics: modelMetricsSchema,
  confusion_matrix: confusionMatrixSchema.nullish(),
  roc_curve: z.array(z.object({ fpr: probability, tpr: probability })).nullish(),
  feature_importance: z.array(topFeatureSchema).nullish(),
})

export const evaluationSetSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  description: z.string().nullish(),
  n: z.number().int().nonnegative(),
  tp: z.number().int().nonnegative(),
  fn: z.number().int().nonnegative(),
  tn: z.number().int().nonnegative(),
  fp: z.number().int().nonnegative(),
  recall: probability,
  false_positive_rate: probability,
  roc_auc: probability.nullish(),
  brier: probability.nullish(),
  ece: probability.nullish(),
})

export const realQrTestSchema = z.object({
  source: z.string(),
  url: z.string(),
  expected: z.enum(['normal', 'zararlı']),
  score: probability,
  prediction: z.enum(['malicious', 'benign', 'uncertain']),
  correct: z.boolean(),
})

export const benchmarkRowSchema = z.object({
  model: z.string(),
  source: z.string(),
  ours: z.boolean(),
  /** Performans sayfasındaki yeri; boş satırlar sayfada gösterilmez */
  group: z.enum(['ours', 'ml_baseline', 'literature']).nullish(),
  accuracy: probability.nullish(),
  accuracy_std: z.number().nullish(),
  f1: probability.nullish(),
  roc_auc: probability.nullish(),
  note: z.string().nullish(),
  link: z.string().nullish(),
})

export const benchmarkSchema = z.object({
  id: z.string(),
  name: z.string(),
  description: z.string().nullish(),
  protocol: z.string(),
  rows: z.array(benchmarkRowSchema),
})

export const goalSchema = z.object({
  name: z.string(),
  target: z.string(),
  actual: z.string(),
  met: z.boolean().nullish(),
  note: z.string().nullish(),
})

export const metricsReportSchema = z.object({
  schema_version: z.string(),
  /** true ise arayüz bu verinin gerçek deney sonucu olmadığını açıkça gösterir */
  is_demo: z.boolean(),
  title: z.string(),
  generated_at: z.string(),
  notes: z.string().nullish(),
  dataset: z
    .object({
      description: z.string().nullish(),
      train_size: z.number().int().nonnegative().nullish(),
      test_size: z.number().int().nonnegative().nullish(),
      positive_ratio: probability.nullish(),
      split_strategy: z.string().nullish(),
    })
    .nullish(),
  models: z.array(modelReportSchema).min(1),
  /** Çalışan modelin farklı test kümelerindeki sonuçları */
  evaluations: z.array(evaluationSetSchema).nullish(),
  /** Telefonla okutulmuş gerçek QR kodların sonuçları */
  real_qr_tests: z.array(realQrTestSchema).nullish(),
  /** Bitirme kabul ölçütleri */
  goals: z.array(goalSchema).nullish(),
  benchmarks: z.array(benchmarkSchema).nullish(),
})

export type MetricsReport = z.infer<typeof metricsReportSchema>
export type ModelReport = z.infer<typeof modelReportSchema>
export type ModelMetrics = z.infer<typeof modelMetricsSchema>
export type ConfusionMatrix = z.infer<typeof confusionMatrixSchema>
export type EvaluationSet = z.infer<typeof evaluationSetSchema>
export type RealQrTest = z.infer<typeof realQrTestSchema>
export type Goal = z.infer<typeof goalSchema>
export type Benchmark = z.infer<typeof benchmarkSchema>
export type BenchmarkRow = z.infer<typeof benchmarkRowSchema>

export function describeIssues(error: z.ZodError): string {
  return error.issues
    .slice(0, 5)
    .map((issue) => `${issue.path.length ? issue.path.join('.') : '(kök)'}: ${issue.message}`)
    .join('; ')
}
