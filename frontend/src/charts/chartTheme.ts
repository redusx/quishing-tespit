import type { ModelMetrics } from '../api/schemas'

/** Sıralı (tek renk tonu) ölçek: karmaşıklık matrisi hücreleri için */
export const SEQUENTIAL_BLUE = ['#cde2fb', '#9ec5f4', '#6da7ec', '#3987e5', '#256abf', '#184f95'] as const

export const METRIC_LABELS: Record<keyof ModelMetrics, string> = {
  accuracy: 'Doğruluk',
  precision: 'Kesinlik',
  recall: 'Yakalama',
  f1: 'F1 skoru',
  false_positive_rate: 'Yanlış alarm',
  roc_auc: 'ROC-AUC',
}
