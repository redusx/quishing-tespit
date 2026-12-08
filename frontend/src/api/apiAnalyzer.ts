import type { Analyzer } from './analyzer'
import { requestJson, type ClientOptions } from './client'
import { analyzeResponseSchema, healthResponseSchema, metricsReportSchema, type HealthResponse, type MetricsReport } from './schemas'

/** Gerçek model: POST /api/analyze */
export function createApiAnalyzer(client: ClientOptions): Analyzer {
  return {
    source: 'api',
    analyze(url, signal) {
      return requestJson(client, '/api/analyze', analyzeResponseSchema, { method: 'POST', body: { url }, signal })
    },
  }
}

export function fetchHealth(client: ClientOptions, signal?: AbortSignal): Promise<HealthResponse> {
  return requestJson(client, '/api/health', healthResponseSchema, { signal })
}

export function fetchMetrics(client: ClientOptions, signal?: AbortSignal): Promise<MetricsReport> {
  return requestJson(client, '/api/metrics', metricsReportSchema, { signal })
}
