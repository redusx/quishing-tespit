import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import demoMetrics from '../demo/demoMetrics.json'
import { metricsReportSchema } from '../api/schemas'
import { readConfig } from '../config'
import { MetricsPage } from '../pages/MetricsPage'
import { checkConsistency } from './consistency'
import { loadBundledDemoMetrics, loadMetricsFile } from './metricsSource'

/** Sunucunun döndürdüğü rapor biçimi: tek model ve literatür kıyası */
const apiReport = {
  ...demoMetrics,
  is_demo: false,
  models: [{ ...demoMetrics.models[0], id: 'karekalkan', name: 'KareKalkan' }],
  benchmarks: [
    {
      id: 'kiyas',
      name: 'Kıyas kümesi',
      protocol: 'rastgele %80/%20',
      rows: [
        { model: 'LightGBM', source: 'Makale 2025', ours: false, group: 'literature', accuracy: 0.829, link: 'https://arxiv.org/abs/1' },
        { model: 'XGBoost', source: 'Bu proje', ours: true, group: 'ml_baseline', accuracy: 0.9 },
        { model: 'KareKalkan', source: 'Bu proje', ours: true, group: 'ours', accuracy: 0.968 },
        { model: 'Ham URL', source: 'Bu proje', ours: true, group: null, accuracy: 0.961 },
      ],
    },
  ],
}

describe('deney sonuçları', () => {
  it('örnek demo verisi şemaya uyar ve demo olarak işaretlidir', () => {
    const parsed = metricsReportSchema.parse(demoMetrics)
    expect(parsed.is_demo).toBe(true)
    expect(parsed.models.map((m) => m.name)).toEqual(['Logistic Regression', 'Random Forest', 'XGBoost'])
  })

  it('demo verisinin metrikleri karmaşıklık matrisiyle tutarlıdır', () => {
    expect(checkConsistency(loadBundledDemoMetrics().report)).toEqual([])
  })

  it('tutarsız metrikleri yakalar', () => {
    const report = loadBundledDemoMetrics().report
    report.models[0].metrics.accuracy = 0.99
    expect(checkConsistency(report)).toEqual([expect.objectContaining({ metric: 'accuracy', modelName: 'Logistic Regression' })])
  })

  it('geçerli JSON dosyasını yükler', async () => {
    const real = { ...demoMetrics, is_demo: false, title: 'Deney 1' }
    const file = new File([JSON.stringify(real)], 'deney1.json', { type: 'application/json' })
    const loaded = await loadMetricsFile(file)
    expect(loaded.origin).toBe('file')
    expect(loaded.report.is_demo).toBe(false)
  })

  it('bozuk JSON dosyasını anlaşılır hatayla reddeder', async () => {
    await expect(loadMetricsFile(new File(['{'], 'x.json'))).rejects.toThrow('geçerli bir JSON değil')
    await expect(loadMetricsFile(new File([JSON.stringify({ models: [] })], 'x.json'))).rejects.toThrow('beklenen yapıda değil')
  })
})

describe('Model performansı sayfası', () => {
  it('demo verisini açık bir uyarıyla ve karşılaştırmayla gösterir', () => {
    render(<MetricsPage config={readConfig({ VITE_API_MODE: 'demo' })} />)
    expect(screen.getByTestId('demo-metrics-banner')).toHaveTextContent('Sentetik demo verisi')
    expect(screen.getByTestId('metrics-report')).toHaveAttribute('data-demo', 'true')
    const comparison = screen.getByTestId('comparison-models')
    expect(comparison).toHaveTextContent('XGBoost')
    expect(comparison).toHaveTextContent('Random Forest')
    expect(screen.getByTestId('confusion-matrix')).toHaveTextContent('1.342')
  })

  it('yüklenen gerçek sonuç dosyasında demo uyarısını kaldırır', async () => {
    render(<MetricsPage config={readConfig({ VITE_API_MODE: 'demo' })} />)
    const real = { ...demoMetrics, is_demo: false, title: 'Deney 1' }
    const file = new File([JSON.stringify(real)], 'deney1.json', { type: 'application/json' })
    await userEvent.upload(screen.getByTestId('metrics-file-input'), file)
    expect(await screen.findByText('Yüklenen dosya: deney1.json')).toBeInTheDocument()
    expect(screen.queryByTestId('demo-metrics-banner')).toBeNull()
  })

  it('sunucudan gelen raporda modeli iki grupla karşılaştırır, gereksiz bölümleri göstermez', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify(apiReport), { headers: { 'Content-Type': 'application/json' } })))
    render(<MetricsPage config={readConfig({ VITE_API_MODE: 'api' })} />)

    const ml = within(await screen.findByTestId('comparison-ml')).getAllByRole('listitem')
    expect(ml.map((li) => li.textContent)).toEqual(['KareKalkan%96,8', 'XGBoost%90,0'])

    const literature = screen.getByTestId('comparison-literature')
    expect(within(literature).getAllByRole('listitem')[0]).toHaveTextContent('KareKalkan')
    expect(within(literature).getByRole('link', { name: 'Makale 2025' })).toHaveAttribute('href', 'https://arxiv.org/abs/1')

    expect(screen.getByTestId('model-summary')).toHaveTextContent('Kesinlik')
    expect(screen.queryByText('Ham URL')).toBeNull()
    expect(screen.queryByText('Sonuç dosyası yükle (JSON)')).toBeNull()
    vi.unstubAllGlobals()
  })
})
