import type { AnalyzeResponse } from './schemas'
import type { AnalysisResult, InputOrigin, ResultSource } from './types'
import type { UrlParts } from '../lib/urlInput'
import type { AppConfig } from '../config'
import { createApiAnalyzer } from './apiAnalyzer'
import { createDemoAnalyzer } from './demoAnalyzer'

/**
 * Analiz servisinin ortak arayüzü. Gerçek API ve demo modu bu arayüzü
 * ayrı ayrı uygular; sonucun kaynağı (source) yanıttan değil, servisten gelir.
 * Böylece bir demo yanıtı hiçbir koşulda gerçek model sonucu olarak işaretlenemez.
 */
export interface Analyzer {
  readonly source: ResultSource
  analyze(url: string, signal?: AbortSignal): Promise<AnalyzeResponse>
}

export function createAnalyzer(config: AppConfig): Analyzer {
  return config.apiMode === 'api'
    ? createApiAnalyzer({ baseUrl: config.apiBaseUrl, timeoutMs: config.apiTimeoutMs })
    : createDemoAnalyzer()
}

let counter = 0
function newId(): string {
  counter += 1
  const random = globalThis.crypto?.randomUUID?.()
  return random ?? `${Date.now().toString(36)}-${counter}`
}

/** API yanıtını arayüz modeline çevirir. Yanıtta olmayan alanlar uydurulmaz. */
export function toAnalysisResult(
  response: AnalyzeResponse,
  context: { source: ResultSource; origin: InputOrigin; url: UrlParts },
): AnalysisResult {
  return {
    id: newId(),
    source: context.source,
    analyzedAt: new Date().toISOString(),
    origin: context.origin,
    url: context.url,
    verdict: response.prediction,
    maliciousProbability: response.malicious_probability,
    threshold: response.threshold ?? null,
    model: { name: response.model_name, version: response.model_version },
    features: response.features ?? {},
    topFeatures: response.top_features && response.top_features.length > 0 ? response.top_features : null,
    explanationType: response.top_features && response.top_features.length > 0 ? response.explanation_type ?? null : null,
  }
}
