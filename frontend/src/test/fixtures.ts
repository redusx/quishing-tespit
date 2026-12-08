import type { AnalyzeResponse } from '../api/schemas'
import type { AnalysisResult } from '../api/types'
import { checkUrl } from '../lib/urlInput'

/** API sözleşmesine uyan örnek yanıt (docs/API_SOZLESMESI.md içindeki örnekle aynı yapı) */
export function apiResponse(overrides: Partial<AnalyzeResponse> = {}): AnalyzeResponse {
  return {
    prediction: 'malicious',
    malicious_probability: 0.94,
    threshold: 0.5,
    model_name: 'Random Forest',
    model_version: '1.0',
    features: { url_length: 42, domain_length: 11, has_ip_address: false, has_https: true, special_character_count: 3 },
    top_features: [
      { name: 'url_length', importance: 0.32 },
      { name: 'special_character_count', importance: 0.21 },
    ],
    explanation_type: 'local',
    ...overrides,
  }
}

export function makeResult(overrides: Partial<AnalysisResult> = {}): AnalysisResult {
  const check = checkUrl('https://giris.ornekbank-dogrula.xyz/hesap?id=8f3a')
  if (!check.ok) throw new Error('fixture URL geçersiz')
  return {
    id: 'test-1',
    source: 'api',
    analyzedAt: '2026-11-03T10:00:00.000Z',
    origin: 'manual',
    url: check.parts,
    verdict: 'malicious',
    maliciousProbability: 0.94,
    threshold: 0.5,
    model: { name: 'Random Forest', version: '1.0' },
    features: { url_length: 42, has_https: true },
    topFeatures: [{ name: 'url_length', importance: 0.32 }],
    explanationType: 'local',
    ...overrides,
  }
}

export function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}
