import { describe, expect, it, vi } from 'vitest'
import { apiResponse, jsonResponse } from '../test/fixtures'
import { createApiAnalyzer } from './apiAnalyzer'
import { ApiError } from './types'

function analyzerWith(fetchImpl: typeof fetch, timeoutMs = 2000) {
  return createApiAnalyzer({ baseUrl: 'http://api.test', timeoutMs, fetchImpl })
}

describe('API analiz servisi', () => {
  // Senaryo 5: API üzerinden başarılı analiz alınması
  it('POST /api/analyze isteği gönderir ve doğrulanmış yanıtı döndürür', async () => {
    const fetchImpl = vi.fn<typeof fetch>().mockResolvedValue(jsonResponse(apiResponse()))
    const result = await analyzerWith(fetchImpl).analyze('https://ornek.com/giris')

    expect(result.prediction).toBe('malicious')
    expect(result.malicious_probability).toBe(0.94)
    expect(fetchImpl).toHaveBeenCalledTimes(1)
    const [url, init] = fetchImpl.mock.calls[0]
    expect(url).toBe('http://api.test/api/analyze')
    expect(init?.method).toBe('POST')
    expect(JSON.parse(String(init?.body))).toEqual({ url: 'https://ornek.com/giris' })
  })

  it('isteğe bağlı alanlar olmadan da yanıtı kabul eder', async () => {
    const minimal = { prediction: 'benign', malicious_probability: 0.1, model_name: 'XGBoost', model_version: '2' }
    const result = await analyzerWith(vi.fn<typeof fetch>().mockResolvedValue(jsonResponse(minimal))).analyze('https://ornek.com')
    expect(result.features).toEqual({})
    expect(result.top_features).toBeUndefined()
  })

  // Senaryo 6: Backend bağlantısının başarısız olması
  it('bağlantı kurulamazsa "network" hatası verir', async () => {
    const fetchImpl = vi.fn<typeof fetch>().mockRejectedValue(new TypeError('Failed to fetch'))
    await expect(analyzerWith(fetchImpl).analyze('https://ornek.com')).rejects.toMatchObject({ kind: 'network' })
  })

  it('süre aşılırsa "timeout" hatası verir', async () => {
    const fetchImpl = vi.fn<typeof fetch>().mockImplementation(
      (_input, init) =>
        new Promise((_resolve, reject) => {
          init?.signal?.addEventListener('abort', () => reject(new DOMException('aborted', 'AbortError')))
        }),
    )
    await expect(analyzerWith(fetchImpl, 30).analyze('https://ornek.com')).rejects.toMatchObject({ kind: 'timeout' })
  })

  it('model yüklenmemişse (503) "model-unavailable" hatası verir', async () => {
    const body = { detail: { code: 'model_not_available', message: 'Model dosyası bulunamadı.' } }
    const fetchImpl = vi.fn<typeof fetch>().mockResolvedValue(jsonResponse(body, 503))
    const error = await analyzerWith(fetchImpl).analyze('https://ornek.com').catch((e: unknown) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({ kind: 'model-unavailable', status: 503, message: 'Model dosyası bulunamadı.' })
  })

  it('doğrulama hatasını (422) "bad-request" olarak bildirir', async () => {
    const body = { detail: [{ msg: 'Yalnızca http ve https desteklenir', loc: ['body', 'url'] }] }
    const fetchImpl = vi.fn<typeof fetch>().mockResolvedValue(jsonResponse(body, 422))
    await expect(analyzerWith(fetchImpl).analyze('https://ornek.com')).rejects.toMatchObject({ kind: 'bad-request' })
  })

  // Senaryo 7: Backend'in beklenmeyen yanıt döndürmesi
  it.each([
    ['eksik alan', { prediction: 'malicious' }],
    ['bilinmeyen sınıf', { ...apiResponse(), prediction: 'phishing' }],
    ['aralık dışı olasılık', { ...apiResponse(), malicious_probability: 1.7 }],
    ['yanlış tür', { ...apiResponse(), malicious_probability: '0.9' }],
    ['dizi', [1, 2, 3]],
  ])('beklenmeyen yanıtı (%s) reddeder', async (_label, body) => {
    const fetchImpl = vi.fn<typeof fetch>().mockResolvedValue(jsonResponse(body))
    await expect(analyzerWith(fetchImpl).analyze('https://ornek.com')).rejects.toMatchObject({ kind: 'invalid-response' })
  })

  it('JSON olmayan yanıtı reddeder', async () => {
    const fetchImpl = vi.fn<typeof fetch>().mockResolvedValue(new Response('<html>Hata</html>', { status: 200 }))
    await expect(analyzerWith(fetchImpl).analyze('https://ornek.com')).rejects.toMatchObject({ kind: 'invalid-response' })
  })

  it('500 hatasını "server" olarak bildirir', async () => {
    const fetchImpl = vi.fn<typeof fetch>().mockResolvedValue(new Response('Internal Server Error', { status: 500 }))
    await expect(analyzerWith(fetchImpl).analyze('https://ornek.com')).rejects.toMatchObject({ kind: 'server', status: 500 })
  })
})
