import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { App } from '../App'
import { readConfig } from '../config'
import { apiResponse, jsonResponse } from '../test/fixtures'

const demoConfig = readConfig({ VITE_API_MODE: 'demo' })
const apiConfig = readConfig({ VITE_API_MODE: 'api', VITE_API_BASE_URL: 'http://api.test', VITE_API_TIMEOUT_MS: '2000' })

function mockFetch(handler: (url: string, init?: RequestInit) => Response | Promise<Response>) {
  return vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => handler(String(input), init))
}

async function submitUrl(value: string) {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Bağlantıyı elle girin'), value)
  await user.click(screen.getByRole('button', { name: 'Analiz et' }))
}

describe('Analiz sayfası', () => {
  it('ilk açılışta yükleme alanını ve boş sonuç alanını gösterir', () => {
    render(<App config={demoConfig} />)
    expect(screen.getByRole('heading', { level: 1, name: 'Okutmadan önce kontrol edin' })).toBeInTheDocument()
    expect(screen.getByTestId('qr-dropzone')).toBeInTheDocument()
    expect(screen.getByTestId('empty-result')).toBeInTheDocument()
  })

  // Senaryo 4: Geçersiz URL girilmesi
  it('geçersiz bağlantıda formun altında hata gösterir ve istek göndermez', async () => {
    const fetchSpy = mockFetch(() => jsonResponse({ status: 'ok', model_loaded: true }))
    render(<App config={apiConfig} />)
    await submitUrl('javascript:alert(1)')
    expect(screen.getByRole('alert')).toHaveTextContent('Yalnızca http:// veya https://')
    expect(screen.getByLabelText('Bağlantıyı elle girin')).toHaveAttribute('aria-invalid', 'true')
    const analyzeCalls = fetchSpy.mock.calls.filter(([input]) => String(input).includes('/api/analyze'))
    expect(analyzeCalls).toHaveLength(0)
  })

  // Senaryo 9: Demo modu
  it('demo modunda sonucu ve demo uyarılarını gösterir', async () => {
    render(<App config={demoConfig} />)
    expect(screen.getByTestId('mode-badge')).toHaveTextContent('Demo modu')
    expect(screen.getByRole('note', { name: 'Demo modu uyarısı' })).toBeInTheDocument()
    await submitUrl('https://ornekbank-dogrula.com/giris')
    expect(await screen.findByTestId('result-panel', {}, { timeout: 3000 })).toHaveAttribute('data-source', 'demo')
    expect(screen.getByTestId('verdict-title')).toHaveTextContent('Zararlı olabilir')
    expect(screen.getByTestId('demo-result-label')).toBeInTheDocument()
  })

  // Senaryo 5: API üzerinden başarılı analiz
  it('API modunda backend yanıtını gösterir ve demo etiketi koymaz', async () => {
    mockFetch((url) => {
      if (url.endsWith('/api/health')) return jsonResponse({ status: 'ok', model_loaded: true, model_name: 'Random Forest', model_version: '1.0' })
      if (url.endsWith('/api/analyze')) return jsonResponse(apiResponse({ prediction: 'benign', malicious_probability: 0.07 }))
      return jsonResponse({ detail: 'yok' }, 404)
    })
    render(<App config={apiConfig} />)
    expect(await screen.findByText('Random Forest v1.0 hazır')).toBeInTheDocument()
    expect(screen.queryByRole('note', { name: 'Demo modu uyarısı' })).toBeNull()

    await submitUrl('https://ornek.com.tr/menu')
    const panel = await screen.findByTestId('result-panel')
    expect(panel).toHaveAttribute('data-source', 'api')
    expect(panel).toHaveAttribute('data-verdict', 'benign')
    expect(screen.getByTestId('verdict-title')).toHaveTextContent('Normal görünüyor')
    expect(screen.queryByTestId('demo-result-label')).toBeNull()
  })

  // Senaryo 6: Backend bağlantısının başarısız olması
  it('backend kapalıysa anlaşılır bir hata gösterir', async () => {
    mockFetch(() => {
      throw new TypeError('Failed to fetch')
    })
    render(<App config={apiConfig} />)
    expect(await screen.findByText('Model API’sine ulaşılamıyor')).toBeInTheDocument()
    await submitUrl('https://ornek.com.tr/menu')
    expect(await screen.findByTestId('error-panel')).toHaveTextContent('Model sunucusuna ulaşılamadı')
    expect(screen.getByRole('button', { name: 'Tekrar dene' })).toBeInTheDocument()
    expect(screen.queryByTestId('result-panel')).toBeNull()
  })

  // Senaryo 7: Backend'in beklenmeyen yanıt döndürmesi
  it('beklenmeyen yanıtta sonuç göstermez, hatayı açıklar', async () => {
    mockFetch((url) => {
      if (url.endsWith('/api/health')) return jsonResponse({ status: 'ok', model_loaded: true })
      return jsonResponse({ sonuc: 'zararlı', skor: 'yüksek' })
    })
    render(<App config={apiConfig} />)
    await submitUrl('https://ornek.com.tr/menu')
    expect(await screen.findByTestId('error-panel')).toHaveTextContent('Sunucudan beklenmeyen yanıt geldi')
    expect(screen.queryByTestId('result-panel')).toBeNull()
  })

  it('model yüklenmemişse bunu açıkça söyler', async () => {
    mockFetch((url) => {
      if (url.endsWith('/api/health')) return jsonResponse({ status: 'ok', model_loaded: false })
      return jsonResponse({ detail: { code: 'model_not_available', message: 'models/model.joblib bulunamadı.' } }, 503)
    })
    render(<App config={apiConfig} />)
    expect(await screen.findByText('API bağlı, model yüklenmedi')).toBeInTheDocument()
    await submitUrl('https://ornek.com.tr/menu')
    expect(await screen.findByTestId('error-panel')).toHaveTextContent('Model henüz yüklenmedi')
  })

  it('başarılı analizi geçmişe yerel olarak kaydeder', async () => {
    render(<App config={demoConfig} />)
    await submitUrl('https://ornek.com.tr/menu')
    await screen.findByTestId('result-panel', {}, { timeout: 3000 })
    const stored = JSON.parse(window.localStorage.getItem('quishing.history.v1') ?? '[]')
    expect(stored).toHaveLength(1)
    expect(stored[0].source).toBe('demo')
    expect(stored[0].url.href).toBe('https://ornek.com.tr/menu')
  })
})
