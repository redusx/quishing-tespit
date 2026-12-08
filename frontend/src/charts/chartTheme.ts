import type { ModelMetrics } from '../api/schemas'

/**
 * Grafik belirteçleri. Kategorik renkler renk körlüğü doğrulamasından geçmiştir
 * (dataviz validate_palette: ilk üç renk tüm çiftlerde ayırt edilebilir).
 * Renk modele değil, modelin rapordaki sırasına göre sabittir.
 */
export const SERIES_COLORS = ['#2a78d6', '#eb6834', '#1baf7a'] as const
/** Üçten fazla model gelirse: tekrar eden renk yerine nötr tonlar (+ tablo görünümü her zaman var) */
export const OVERFLOW_COLORS = ['#6b7480', '#9aa3ae', '#4a5563'] as const

export function seriesColor(index: number): string {
  return SERIES_COLORS[index] ?? OVERFLOW_COLORS[(index - SERIES_COLORS.length) % OVERFLOW_COLORS.length]
}

export const AXIS = {
  tick: { fill: '#5f6874', fontSize: 12 },
  line: '#9aa3ae',
  grid: '#e3e7eb',
} as const

/** Sıralı (tek renk tonu) ölçek: karmaşıklık matrisi hücreleri için */
export const SEQUENTIAL_BLUE = ['#cde2fb', '#9ec5f4', '#6da7ec', '#3987e5', '#256abf', '#184f95'] as const

export type MetricKey = keyof ModelMetrics

export const METRIC_LABELS: Record<MetricKey, { short: string; long: string; lowerIsBetter?: boolean }> = {
  accuracy: { short: 'Doğruluk', long: 'Doğruluk (Accuracy)' },
  precision: { short: 'Kesinlik', long: 'Kesinlik (Precision)' },
  recall: { short: 'Duyarlılık', long: 'Duyarlılık (Recall)' },
  f1: { short: 'F1', long: 'F1 skoru' },
  false_positive_rate: { short: 'Yanlış alarm', long: 'Yanlış alarm oranı (FPR)', lowerIsBetter: true },
  roc_auc: { short: 'ROC-AUC', long: 'ROC-AUC' },
}

export const TABLE_METRICS: MetricKey[] = ['accuracy', 'precision', 'recall', 'f1', 'false_positive_rate', 'roc_auc']
