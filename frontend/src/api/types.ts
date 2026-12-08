import type { FeatureValue } from './schemas'
import type { UrlParts } from '../lib/urlInput'

/** Sonucun nereden geldiği. Arayüz demo sonuçlarını her yerde ayrıca işaretler. */
export type ResultSource = 'api' | 'demo'

export type Verdict = 'malicious' | 'benign' | 'uncertain'

export type InputOrigin = 'qr-image' | 'camera' | 'manual'

/** Arayüzün kullandığı analiz sonucu modeli */
export interface AnalysisResult {
  id: string
  source: ResultSource
  analyzedAt: string
  origin: InputOrigin
  url: UrlParts
  verdict: Verdict
  maliciousProbability: number
  threshold: number | null
  model: { name: string; version: string }
  /** Modelin döndürdüğü özellikler. Model döndürmediyse boş kalır. */
  features: Record<string, FeatureValue>
  /** Modelin döndürdüğü açıklama. Model döndürmediyse null. */
  topFeatures: { name: string; importance: number }[] | null
  explanationType: 'local' | 'global' | null
}

export type ApiErrorKind =
  | 'network'
  | 'timeout'
  | 'aborted'
  | 'model-unavailable'
  | 'bad-request'
  | 'server'
  | 'invalid-response'

export class ApiError extends Error {
  readonly kind: ApiErrorKind
  readonly status?: number
  readonly code?: string

  constructor(kind: ApiErrorKind, message: string, options: { status?: number; code?: string; cause?: unknown } = {}) {
    super(message, { cause: options.cause })
    this.name = 'ApiError'
    this.kind = kind
    this.status = options.status
    this.code = options.code
  }
}
