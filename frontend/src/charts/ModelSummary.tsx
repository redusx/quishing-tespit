import type { ModelReport } from '../api/schemas'
import { formatInteger, formatMetric, formatPercentFixed } from '../lib/format'

/** Modelin test sonucu: öne çıkan kesinlik değeri ve yanında temel ölçümler */
export function ModelSummary({ model, testSize }: { model: ModelReport; testSize?: number | null }) {
  const { metrics, confusion_matrix: cm } = model
  const items = [
    { label: 'Yanlış alarm', value: formatPercentFixed(metrics.false_positive_rate), text: 'Normal adreslere “zararlı” deme oranı' },
    { label: 'Yakalama', value: formatPercentFixed(metrics.recall), text: 'Oltalama adreslerinin bulunan kısmı' },
    { label: 'Doğruluk', value: formatPercentFixed(metrics.accuracy), text: 'Tüm adreslerde doğru karar oranı' },
    { label: 'F1 skoru', value: formatMetric(metrics.f1), text: 'Kesinlik ve yakalama dengesi, en iyisi 1' },
    ...(metrics.roc_auc != null
      ? [{ label: 'ROC-AUC', value: formatMetric(metrics.roc_auc), text: 'Normal ile zararlıyı ayırma gücü, en iyisi 1' }]
      : []),
    ...(testSize != null ? [{ label: 'Test adresi', value: formatInteger(testSize), text: 'Bu siteler eğitimde hiç yoktu' }] : []),
  ]
  return (
    <div className="grid gap-4 lg:grid-cols-[5fr_7fr]" data-testid="model-summary">
      <div className="flex flex-col justify-between gap-8 rounded-[10px] bg-accent p-7 text-white sm:p-9">
        <p className="text-2xl font-bold tracking-[-0.01em]">{model.name}</p>
        <div>
          <p className="text-[4.5rem] font-extrabold leading-none tracking-[-0.04em] sm:text-[6rem]">{formatPercentFixed(metrics.precision)}</p>
          <p className="mt-4 text-2xl font-bold">Kesinlik</p>
          <p className="mt-1.5 text-lg leading-relaxed">
            {cm
              ? `“Zararlı” dediği ${formatInteger(cm.tp + cm.fp)} adresin ${formatInteger(cm.tp)} tanesi gerçekten zararlıydı.`
              : '“Zararlı” dediği adreslerin gerçekten zararlı olan kısmı.'}
          </p>
        </div>
      </div>
      <dl className="grid gap-px overflow-hidden rounded-[10px] border border-rule bg-rule sm:grid-cols-2">
        {items.map((item) => (
          <div key={item.label} className="flex flex-col bg-surface p-6">
            <dt className="text-lg font-semibold text-ink">{item.label}</dt>
            <dd className="order-first text-[2.75rem] font-extrabold leading-tight tracking-[-0.03em] text-ink">{item.value}</dd>
            <dd className="mt-0.5 text-[17px] leading-snug text-ink-2">{item.text}</dd>
          </div>
        ))}
      </dl>
    </div>
  )
}
