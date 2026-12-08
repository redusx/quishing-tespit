import { render, screen, within } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { makeResult } from '../../test/fixtures'
import { ResultPanel } from './ResultPanel'

// Senaryo 8: Zararlı ve normal sonuçların doğru görselleştirilmesi
describe('ResultPanel', () => {
  it.each([
    ['malicious', 'Zararlı olabilir', 'bg-danger-soft'],
    ['benign', 'Normal görünüyor', 'bg-safe-soft'],
    ['uncertain', 'Belirsiz', 'bg-caution-soft'],
  ] as const)('%s sonucu doğru başlık ve renkle gösterilir', (verdict, title, bandClass) => {
    render(<ResultPanel result={makeResult({ verdict })} />)
    const panel = screen.getByTestId('result-panel')
    expect(panel).toHaveAttribute('data-verdict', verdict)
    const heading = screen.getByTestId('verdict-title')
    expect(heading).toHaveTextContent(title)
    expect(heading.closest('header')).toHaveClass(bandClass)
  })

  it('olasılığı yüzde olarak ve erişilebilir ölçerle gösterir', () => {
    render(<ResultPanel result={makeResult({ maliciousProbability: 0.94 })} />)
    expect(screen.getByTestId('probability-value')).toHaveTextContent('%94')
    expect(screen.getByRole('meter')).toHaveAttribute('aria-valuenow', '94')
  })

  it('URL, alan adı, model adı ve sürümü gösterir', () => {
    render(<ResultPanel result={makeResult()} />)
    expect(screen.getByTestId('analyzed-url')).toHaveTextContent('https://giris.ornekbank-dogrula.xyz/hesap?id=8f3a')
    expect(screen.getByTestId('registrable-domain')).toHaveTextContent('ornekbank-dogrula.xyz')
    expect(screen.getByTestId('model-name')).toHaveTextContent('Random Forest')
    expect(screen.getByText('1.0')).toBeInTheDocument()
  })

  it('bağlantıyı tıklanabilir hale getirmez (otomatik açılma riski yok)', () => {
    const { container } = render(<ResultPanel result={makeResult()} />)
    expect(container.querySelectorAll('a[href*="ornekbank"]').length).toBe(0)
    expect(container.querySelectorAll('a').length).toBe(0)
  })

  it('URL içindeki HTML kodunu çalıştırmaz, düz metin olarak gösterir', () => {
    const result = makeResult()
    result.url = { ...result.url, rest: '/<img src=x onerror=alert(1)>' }
    const { container } = render(<ResultPanel result={result} />)
    expect(container.querySelector('img')).toBeNull()
    expect(screen.getByTestId('analyzed-url')).toHaveTextContent('<img src=x onerror=alert(1)>')
  })

  it('model açıklama döndürmediyse açıklama göstermez', () => {
    render(<ResultPanel result={makeResult({ topFeatures: null, explanationType: null, features: {} })} />)
    expect(screen.getByText('Model bu tahmin için bir açıklama döndürmedi.')).toBeInTheDocument()
    expect(screen.queryByText(/Analiz edilen URL özellikleri/)).toBeNull()
  })

  it('genel (global) açıklamayı bu bağlantıya özgü değilmiş gibi etiketler', () => {
    render(<ResultPanel result={makeResult({ explanationType: 'global' })} />)
    expect(screen.getByText('Modelin genel olarak en çok kullandığı özellikler')).toBeInTheDocument()
    expect(screen.getByText(/bu bağlantıya özgü değildir/)).toBeInTheDocument()
  })

  it('kesin güvenlik garantisi olmadığını belirtir', () => {
    render(<ResultPanel result={makeResult()} />)
    expect(screen.getByTestId('result-disclaimer')).toHaveTextContent('kesin bir güvenlik garantisi değildir')
  })

  // Senaryo 9: Demo ve gerçek sonuçların ayrılması
  it('demo sonucunu açıkça işaretler', () => {
    render(<ResultPanel result={makeResult({ source: 'demo' })} />)
    expect(screen.getByTestId('demo-result-label')).toHaveTextContent('Demo sonucu')
    expect(screen.getByTestId('result-panel')).toHaveAttribute('data-source', 'demo')
    expect(screen.getByTestId('result-disclaimer')).toHaveTextContent('demo yanıtıdır')
  })

  it('gerçek API sonucunda demo etiketi göstermez', () => {
    render(<ResultPanel result={makeResult({ source: 'api' })} />)
    expect(screen.queryByTestId('demo-result-label')).toBeNull()
    const panel = screen.getByTestId('result-panel')
    expect(within(panel).getByText('Model API’si')).toBeInTheDocument()
  })
})
