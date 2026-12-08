import type { z } from 'zod'
import { ApiError } from './types'
import { describeIssues, errorBodySchema } from './schemas'

export interface ClientOptions {
  baseUrl: string
  timeoutMs: number
  fetchImpl?: typeof fetch
}

interface RequestOptions {
  method?: 'GET' | 'POST'
  body?: unknown
  signal?: AbortSignal
}

/**
 * Backend'e JSON isteği gönderir, yanıtı şemayla doğrular ve
 * her hatayı arayüzün anlayabileceği bir ApiError türüne çevirir.
 */
export async function requestJson<T extends z.ZodType>(
  client: ClientOptions,
  path: string,
  schema: T,
  options: RequestOptions = {},
): Promise<z.infer<T>> {
  const fetchImpl = client.fetchImpl ?? globalThis.fetch.bind(globalThis)
  const controller = new AbortController()
  let timedOut = false
  const timer = setTimeout(() => {
    timedOut = true
    controller.abort()
  }, client.timeoutMs)
  const onExternalAbort = () => controller.abort()
  options.signal?.addEventListener('abort', onExternalAbort, { once: true })

  let response: Response
  try {
    response = await fetchImpl(`${client.baseUrl}${path}`, {
      method: options.method ?? 'GET',
      headers: options.body === undefined ? { Accept: 'application/json' } : { Accept: 'application/json', 'Content-Type': 'application/json' },
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
      signal: controller.signal,
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
    })
  } catch (cause) {
    if (timedOut) throw new ApiError('timeout', `Sunucu ${Math.round(client.timeoutMs / 1000)} saniye içinde yanıt vermedi.`, { cause })
    if (options.signal?.aborted) throw new ApiError('aborted', 'İstek iptal edildi.', { cause })
    throw new ApiError('network', 'Model sunucusuna bağlanılamadı. Backend çalışıyor mu ve adresi doğru mu?', { cause })
  } finally {
    clearTimeout(timer)
    options.signal?.removeEventListener('abort', onExternalAbort)
  }

  const text = await response.text().catch(() => '')
  let body: unknown = undefined
  if (text.length > 0) {
    try {
      body = JSON.parse(text)
    } catch {
      body = undefined
    }
  }

  if (!response.ok) throw toHttpError(response.status, body)

  if (body === undefined) {
    throw new ApiError('invalid-response', 'Sunucu JSON olmayan bir yanıt döndürdü.', { status: response.status })
  }
  const parsed = schema.safeParse(body)
  if (!parsed.success) {
    throw new ApiError('invalid-response', `Sunucu yanıtı beklenen yapıda değil (${describeIssues(parsed.error)}).`, {
      status: response.status,
      cause: parsed.error,
    })
  }
  return parsed.data
}

function toHttpError(status: number, body: unknown): ApiError {
  const parsed = errorBodySchema.safeParse(body)
  let code: string | undefined
  let message: string | undefined
  if (parsed.success) {
    const detail = parsed.data.detail
    if (typeof detail === 'string') message = detail
    else if (Array.isArray(detail)) message = detail.map((d) => d.msg).join('; ')
    else {
      code = detail.code
      message = detail.message
    }
  }

  if (status === 503 && (code === 'model_not_available' || code === undefined)) {
    return new ApiError('model-unavailable', message ?? 'Model sunucuda henüz yüklü değil.', { status, code })
  }
  if (status === 400 || status === 422) {
    return new ApiError('bad-request', message ?? 'Sunucu isteği geçersiz buldu.', { status, code })
  }
  return new ApiError('server', message ?? `Sunucu hatası (HTTP ${status}).`, { status, code })
}
