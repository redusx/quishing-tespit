import { describe, expect, it, vi } from 'vitest'
import { readConfig } from '../config'
import { checkUrl } from '../lib/urlInput'
import { apiResponse } from '../test/fixtures'
import { createAnalyzer, toAnalysisResult } from './analyzer'
import { createDemoAnalyzer, demoRespond, DEMO_MODEL_NAME } from './demoAnalyzer'
import { analyzeResponseSchema } from './schemas'

const parts = () => {
  const check = checkUrl('https://ornek.com/giris')
  if (!check.ok) throw new Error('geçersiz')
  return check.parts
}

// Senaryo 9: Demo ve gerçek model modlarının birbirinden ayrılması
describe('demo ve gerçek mod ayrımı', () => {
  it('ortam değişkenine göre doğru servisi seçer', () => {
    expect(createAnalyzer(readConfig({ VITE_API_MODE: 'demo' })).source).toBe('demo')
    expect(createAnalyzer(readConfig({ VITE_API_MODE: 'api' })).source).toBe('api')
    expect(createAnalyzer(readConfig({})).source).toBe('demo')
    expect(createAnalyzer(readConfig({ VITE_API_MODE: 'yanlis' })).source).toBe('demo')
  })

  it('demo servisi hiçbir ağ isteği yapmaz', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
    await createDemoAnalyzer(0).analyze('https://ornek.com/giris')
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('sonucun kaynağını yanıttan değil servisten alır', () => {
    // Yanıt gerçek bir model adı taşısa bile demo servisinden geldiyse "demo" olarak işaretlenir.
    const result = toAnalysisResult(apiResponse({ model_name: 'Random Forest' }), { source: 'demo', origin: 'manual', url: parts() })
    expect(result.source).toBe('demo')
  })

  it('demo yanıtı API sözleşmesine uyar ve model olmadığını adında belirtir', () => {
    const response = demoRespond('https://ornek.com/giris')
    expect(analyzeResponseSchema.safeParse(response).success).toBe(true)
    expect(response.model_name).toBe(DEMO_MODEL_NAME)
    expect(response.model_name).toMatch(/model değil/)
  })

  it('demo kuralları her durumu üretebilir', () => {
    expect(demoRespond('https://ornek.com.tr/hakkimizda').prediction).toBe('benign')
    expect(demoRespond('https://ornekbank-dogrula.com/giris').prediction).toBe('malicious')
    expect(demoRespond('http://192.168.1.20/').prediction).toBe('malicious')
    expect(demoRespond('https://bit.ly/3abcde').prediction).toBe('uncertain')
  })
})

describe('toAnalysisResult', () => {
  it('model açıklama döndürmezse açıklama uydurmaz', () => {
    const result = toAnalysisResult(apiResponse({ top_features: null, explanation_type: 'local', features: {} }), {
      source: 'api',
      origin: 'manual',
      url: parts(),
    })
    expect(result.topFeatures).toBeNull()
    expect(result.explanationType).toBeNull()
    expect(result.features).toEqual({})
  })
})
