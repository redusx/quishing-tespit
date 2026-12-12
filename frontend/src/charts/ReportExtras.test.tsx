import { render, screen, within } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { EvaluationsTable, GoalsTable, RealQrTable } from './ReportExtras'

describe('rapor ek bölümleri', () => {
  it('hedef özetini ve ölçülemeyen hedefleri gösterir', () => {
    render(
      <GoalsTable
        goals={[
          { name: 'İç test FPR', target: '≤ %2', actual: '%1,5', met: true },
          { name: 'Gerçek QR', target: '≤ %5', actual: '3/5', met: false },
          { name: 'Kısayol denetimi', target: 'AUC ≤ 0,70', actual: 'ölçülemedi', met: null },
        ]}
      />,
    )
    expect(screen.getByTestId('goals-summary')).toHaveTextContent('1/3 hedef karşılandı')
    const table = screen.getByTestId('goals-table')
    expect(within(table).getByText('✓ Karşılandı')).toBeInTheDocument()
    expect(within(table).getByText('✗ Karşılanmadı')).toBeInTheDocument()
    expect(within(table).getByText('? Ölçülemedi')).toBeInTheDocument()
  })

  it('gerçek QR sonucunda yanlış alarmı ve kaçırılanı ayırır', () => {
    render(
      <RealQrTable
        tests={[
          { source: 'Ürün etiketi', url: 'https://a.com/x', expected: 'normal', score: 0.99, prediction: 'malicious', correct: false },
          { source: 'Oltalama', url: 'https://b.top/login', expected: 'zararlı', score: 0.1, prediction: 'benign', correct: false },
          { source: 'Menü', url: 'https://c.com/', expected: 'normal', score: 0.1, prediction: 'benign', correct: true },
        ]}
      />,
    )
    expect(screen.getByTestId('real-qr-summary')).toHaveTextContent('1/3 QR doğru sonuçlandı')
    expect(screen.getByText('✗ Yanlış alarm')).toBeInTheDocument()
    expect(screen.getByText('✗ Kaçırıldı')).toBeInTheDocument()
  })

  it('değerlendirme kümesinde oranı ve ham sayıları gösterir', () => {
    render(
      <EvaluationsTable
        evaluations={[{ id: 'test', name: 'İç test', n: 100, tp: 40, fn: 10, tn: 49, fp: 1, recall: 0.8, false_positive_rate: 0.02 }]}
      />,
    )
    const table = screen.getByTestId('evaluations-table')
    expect(within(table).getByText('40/50')).toBeInTheDocument()
    expect(within(table).getByText('1/50')).toBeInTheDocument()
  })
})
