/**
 * Uygulama ayarları. Değerler .env dosyasındaki VITE_ değişkenlerinden okunur.
 * Ayrıntılar için .env.example dosyasına bakın.
 */
export type ApiMode = 'demo' | 'api'

export interface AppConfig {
  apiMode: ApiMode
  apiBaseUrl: string
  apiTimeoutMs: number
  maxUploadBytes: number
}

function readNumber(value: string | undefined, fallback: number): number {
  const parsed = Number(value)
  return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback
}

export function readConfig(env: Record<string, string | undefined>): AppConfig {
  const rawMode = (env.VITE_API_MODE ?? 'demo').trim().toLowerCase()
  return {
    apiMode: rawMode === 'api' ? 'api' : 'demo',
    apiBaseUrl: (env.VITE_API_BASE_URL ?? '').trim().replace(/\/+$/, ''),
    apiTimeoutMs: readNumber(env.VITE_API_TIMEOUT_MS, 10_000),
    maxUploadBytes: Math.round(readNumber(env.VITE_MAX_UPLOAD_MB, 5) * 1024 * 1024),
  }
}

export const config: AppConfig = readConfig(import.meta.env as Record<string, string | undefined>)
