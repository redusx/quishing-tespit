import { useEffect, useState } from 'react'
import type { AppConfig } from '../config'
import { fetchHealth } from './apiAnalyzer'
import type { HealthResponse } from './schemas'

export type BackendState =
  | { kind: 'demo' }
  | { kind: 'checking' }
  | { kind: 'ready'; health: HealthResponse }
  | { kind: 'no-model'; health: HealthResponse }
  | { kind: 'unreachable'; message: string }

/** API modunda backend'in ve modelin hazır olup olmadığını kontrol eder. */
export function useBackendHealth(config: AppConfig): BackendState {
  const [state, setState] = useState<BackendState>(config.apiMode === 'demo' ? { kind: 'demo' } : { kind: 'checking' })

  useEffect(() => {
    if (config.apiMode === 'demo') return
    const controller = new AbortController()
    fetchHealth({ baseUrl: config.apiBaseUrl, timeoutMs: config.apiTimeoutMs }, controller.signal)
      .then((health) => setState(health.model_loaded ? { kind: 'ready', health } : { kind: 'no-model', health }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        setState({ kind: 'unreachable', message: error instanceof Error ? error.message : String(error) })
      })
    return () => controller.abort()
  }, [config.apiMode, config.apiBaseUrl, config.apiTimeoutMs])

  return state
}
