import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import type { MetricsReport, ModelReport } from '../api/schemas'
import { comparisonsOf } from './ModelComparison'
import { ModelSummary } from './ModelSummary'

const model: ModelReport = {
  id: 'm',
  name: 'Model',
  metrics: { accuracy: 0.8, precision: 0.9, recall: 0.7, f1: 0.788, false_positive_rate: 0.1, roc_auc: null },
}
const report = (extra: Partial<MetricsReport>): MetricsReport => ({
  schema_version: '1.1', is_demo: false, title: 'Rapor', generated_at: '2026-12-30', models: [model], ...extra,
})

describe('karşılaştırma ve özet', () => {
  it('kıyas kümesi yoksa rapordaki modelleri doğruluğa göre sıralar', () => {
    const better = { ...model, id: 'b', name: 'Daha iyi', metrics: { ...model.metrics, accuracy: 0.95 } }
    const [comparison] = comparisonsOf(report({ models: [model, better] }))
    expect(comparison.rows.map((r) => r.name)).toEqual(['Daha iyi', 'Model'])
  })

  it('karşılaştıracak başka model yoksa bölüm üretmez', () => {
    expect(comparisonsOf(report({}))).toEqual([])
    const onlyOurs = { id: 'k', name: 'Kıyas', protocol: '', rows: [{ model: 'Model', source: 'Bu proje', ours: true, group: 'ours' as const, accuracy: 0.9 }] }
    expect(comparisonsOf(report({ benchmarks: [onlyOurs] }))).toEqual([])
  })

  it('AUC veya karmaşıklık matrisi verilmediğinde özet yine çalışır', () => {
    render(<ModelSummary model={model} />)
    expect(screen.getByTestId('model-summary')).toHaveTextContent('%90,0')
    expect(screen.queryByText('ROC-AUC')).toBeNull()
    expect(screen.queryByText('Test adresi')).toBeNull()
  })
})
