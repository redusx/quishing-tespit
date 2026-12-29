const percentFormatter = new Intl.NumberFormat('tr-TR', { style: 'percent', maximumFractionDigits: 1 })
const fixedPercentFormatter = new Intl.NumberFormat('tr-TR', { style: 'percent', minimumFractionDigits: 1, maximumFractionDigits: 1 })
const numberFormatter = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 3 })
const integerFormatter = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 0 })
const dateFormatter = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeStyle: 'short' })

export function formatPercent(value: number): string {
  return percentFormatter.format(value)
}

/** Yan yana okunan yüzdeler: ondalık her zaman yazılır (%90,0) */
export function formatPercentFixed(value: number): string {
  return fixedPercentFormatter.format(value)
}

/** 0–1 arası metrik değeri, tabloda üç ondalıkla */
export function formatMetric(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return value.toLocaleString('tr-TR', { minimumFractionDigits: 3, maximumFractionDigits: 3 })
}

export function formatNumber(value: number): string {
  return numberFormatter.format(value)
}

export function formatInteger(value: number): string {
  return integerFormatter.format(value)
}

export function formatDateTime(iso: string): string {
  const date = new Date(iso)
  return Number.isNaN(date.getTime()) ? iso : dateFormatter.format(date)
}

export function formatFeatureValue(value: unknown): string {
  if (typeof value === 'boolean') return value ? 'Evet' : 'Hayır'
  if (typeof value === 'number') return Number.isFinite(value) ? formatNumber(value) : String(value)
  if (value === null || value === undefined) return '—'
  return String(value)
}
