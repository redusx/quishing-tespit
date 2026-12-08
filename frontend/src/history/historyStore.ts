import type { AnalysisResult } from '../api/types'

/**
 * Analiz geçmişi yalnızca bu tarayıcının yerel depolamasında (localStorage) tutulur.
 * Hiçbir sunucuya gönderilmez. Depolama kapalıysa veya bozuksa uygulama
 * geçmişsiz çalışmaya devam eder.
 */
export const HISTORY_KEY = 'quishing.history.v1'
export const HISTORY_LIMIT = 50

function getStorage(): Storage | null {
  try {
    return globalThis.localStorage ?? null
  } catch {
    return null
  }
}

function isResult(value: unknown): value is AnalysisResult {
  if (typeof value !== 'object' || value === null) return false
  const v = value as Partial<AnalysisResult>
  return (
    typeof v.id === 'string' &&
    (v.source === 'api' || v.source === 'demo') &&
    typeof v.analyzedAt === 'string' &&
    typeof v.maliciousProbability === 'number' &&
    (v.verdict === 'malicious' || v.verdict === 'benign' || v.verdict === 'uncertain') &&
    typeof v.url === 'object' &&
    v.url !== null &&
    typeof v.url.href === 'string'
  )
}

export function loadHistory(): AnalysisResult[] {
  const storage = getStorage()
  if (!storage) return []
  try {
    const raw = storage.getItem(HISTORY_KEY)
    if (!raw) return []
    const parsed: unknown = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed.filter(isResult).slice(0, HISTORY_LIMIT) : []
  } catch {
    return []
  }
}

function save(entries: AnalysisResult[]): boolean {
  const storage = getStorage()
  if (!storage) return false
  try {
    storage.setItem(HISTORY_KEY, JSON.stringify(entries))
    return true
  } catch {
    return false
  }
}

export function addToHistory(result: AnalysisResult): AnalysisResult[] {
  const next = [result, ...loadHistory().filter((r) => r.id !== result.id)].slice(0, HISTORY_LIMIT)
  save(next)
  return next
}

export function removeFromHistory(id: string): AnalysisResult[] {
  const next = loadHistory().filter((r) => r.id !== id)
  save(next)
  return next
}

export function clearHistory(): void {
  const storage = getStorage()
  try {
    storage?.removeItem(HISTORY_KEY)
  } catch {
    // depolama erişilemezse yapılacak bir şey yok
  }
}
