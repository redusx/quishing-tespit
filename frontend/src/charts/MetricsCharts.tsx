import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { ModelReport } from '../api/schemas'
import { formatMetric, formatPercent } from '../lib/format'
import { AXIS, METRIC_LABELS, seriesColor, type MetricKey } from './chartTheme'
import { ChartFigure, ChartLegend, makeTooltip } from './ChartParts'

const GROUPED_METRICS: MetricKey[] = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
const percentTick = (value: number) => formatPercent(value)
/** Tek serili grafiklerde birinci kategorik renk */
const SERIES_SINGLE = seriesColor(0)

/** Doğruluk, kesinlik, duyarlılık, F1 ve ROC-AUC: modeller yan yana sütunlar */
export function GroupedMetricsChart({ models }: { models: ModelReport[] }) {
  const metrics = GROUPED_METRICS.filter((key) => models.some((m) => m.metrics[key] !== null && m.metrics[key] !== undefined))
  const data = metrics.map((key) => {
    const row: Record<string, string | number | null> = { metric: METRIC_LABELS[key].short }
    models.forEach((model) => {
      row[model.id] = model.metrics[key] ?? null
    })
    return row
  })
  return (
    <ChartFigure
      title="Metrik karşılaştırması"
      description="Tüm metrikler 0 ile 1 arasındadır; yüksek değer daha iyidir. Sütunlar sıfırdan başlar, bu yüzden küçük farklar için tabloya bakın."
      legend={<ChartLegend items={models.map((m, i) => ({ label: m.name, color: seriesColor(i) }))} />}
    >
      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: -8 }} barGap={2} barCategoryGap="22%">
            <CartesianGrid vertical={false} stroke={AXIS.grid} />
            <XAxis dataKey="metric" tick={AXIS.tick} tickLine={false} axisLine={{ stroke: AXIS.line }} interval={0} />
            <YAxis domain={[0, 1]} ticks={[0, 0.25, 0.5, 0.75, 1]} tickFormatter={percentTick} tick={AXIS.tick} tickLine={false} axisLine={false} width={52} />
            <Tooltip cursor={{ fill: 'rgba(21,32,43,0.04)' }} content={makeTooltip(formatMetric)} />
            {models.map((model, index) => (
              <Bar
                key={model.id}
                dataKey={model.id}
                name={model.name}
                fill={seriesColor(index)}
                maxBarSize={24}
                radius={[4, 4, 0, 0]}
                isAnimationActive={false}
              />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </div>
    </ChartFigure>
  )
}

interface SingleMetricProps {
  models: ModelReport[]
  metric: MetricKey
  title: string
  description: string
}

/** Tek bir metrik için yatay çubuklar (F1 ve yanlış alarm oranı). Değer çubuğun ucunda yazılır. */
export function SingleMetricChart({ models, metric, title, description }: SingleMetricProps) {
  const lowerIsBetter = METRIC_LABELS[metric].lowerIsBetter === true
  const data = models
    .map((model, index) => {
      const value = model.metrics[metric] ?? 0
      return { name: model.name, value, label: formatMetric(value), color: seriesColor(index) }
    })
    .sort((a, b) => (lowerIsBetter ? a.value - b.value : b.value - a.value))
  const max = Math.max(...data.map((d) => d.value))
  const domainMax = metric === 'false_positive_rate' ? Math.max(0.05, Math.ceil(max * 120) / 100) : 1

  return (
    <ChartFigure title={title} description={description}>
      <div className="w-full" style={{ height: 56 + data.length * 44 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ top: 0, right: 56, bottom: 0, left: 0 }}>
            <CartesianGrid horizontal={false} stroke={AXIS.grid} />
            <XAxis type="number" domain={[0, domainMax]} tickFormatter={percentTick} tick={AXIS.tick} tickLine={false} axisLine={{ stroke: AXIS.line }} />
            <YAxis type="category" dataKey="name" tick={{ ...AXIS.tick, fill: '#4a5563', fontSize: 13 }} tickLine={false} axisLine={false} width={136} />
            <Tooltip cursor={{ fill: 'rgba(21,32,43,0.04)' }} content={makeTooltip(formatMetric)} />
            <Bar dataKey="value" name={METRIC_LABELS[metric].long} maxBarSize={20} radius={[0, 4, 4, 0]} isAnimationActive={false}>
              {data.map((entry) => (
                <Cell key={entry.name} fill={entry.color} />
              ))}
              <LabelList dataKey="label" position="right" fill="#15202b" fontSize={13} />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </ChartFigure>
  )
}

/** ROC eğrileri. Köşegen rastgele tahmini gösterir. */
export function RocChart({ models }: { models: ModelReport[] }) {
  const withCurves = models
    .map((model, index) => ({ model, index }))
    .filter(({ model }) => model.roc_curve && model.roc_curve.length > 1)
  if (withCurves.length === 0) return null
  return (
    <ChartFigure
      title="ROC eğrisi"
      description="Eğri sol üst köşeye ne kadar yakınsa model o kadar iyi ayırt ediyor demektir. Gri köşegen rastgele tahmini gösterir."
      legend={
        <ChartLegend
          items={withCurves.map(({ model, index }) => ({
            label: model.name,
            color: seriesColor(index),
            detail: model.metrics.roc_auc != null ? `AUC ${formatMetric(model.metrics.roc_auc)}` : undefined,
          }))}
        />
      }
    >
      {/* Sabit, ekran boyuna göre değişen yükseklik: aspect-ratio + max-height + %100 yükseklikli grafik
          bazı tarayıcılarda (özellikle Safari) kutuyu çökertip grafiği alttaki bölümün üstüne taşırıyordu. */}
      <div className="relative h-64 w-full overflow-hidden sm:h-80 lg:h-[22rem]">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart margin={{ top: 8, right: 16, bottom: 20, left: 4 }}>
            <CartesianGrid stroke={AXIS.grid} />
            <XAxis
              type="number"
              dataKey="fpr"
              domain={[0, 1]}
              ticks={[0, 0.25, 0.5, 0.75, 1]}
              tickFormatter={percentTick}
              tick={AXIS.tick}
              tickLine={false}
              axisLine={{ stroke: AXIS.line }}
              label={{ value: 'Yanlış pozitif oranı', position: 'insideBottom', offset: -12, fill: '#5f6874', fontSize: 12 }}
              allowDuplicatedCategory={false}
            />
            <YAxis
              type="number"
              domain={[0, 1]}
              ticks={[0, 0.25, 0.5, 0.75, 1]}
              tickFormatter={percentTick}
              tick={AXIS.tick}
              tickLine={false}
              axisLine={false}
              width={52}
              label={{ value: 'Doğru pozitif oranı', angle: -90, position: 'insideLeft', offset: 14, fill: '#5f6874', fontSize: 12, dy: 60 }}
            />
            <ReferenceLine segment={[{ x: 0, y: 0 }, { x: 1, y: 1 }]} stroke="#9aa3ae" strokeWidth={1} ifOverflow="hidden" />
            <Tooltip content={makeTooltip(formatMetric, (fpr) => `Yanlış pozitif oranı ${formatMetric(Number(fpr))}`)} />
            {withCurves.map(({ model, index }) => (
              <Line
                key={model.id}
                data={model.roc_curve ?? []}
                dataKey="tpr"
                name={model.name}
                type="monotone"
                stroke={seriesColor(index)}
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 4, strokeWidth: 2, stroke: '#ffffff' }}
                isAnimationActive={false}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </ChartFigure>
  )
}

/** Seçili modelin özellik önemleri (en fazla 10). Tek seri, tek renk. */
export function FeatureImportanceChart({ model, labelFor }: { model: ModelReport; labelFor: (name: string) => string }) {
  const items = (model.feature_importance ?? [])
    .slice()
    .sort((a, b) => Math.abs(b.importance) - Math.abs(a.importance))
    .slice(0, 10)
    .map((item) => ({ name: labelFor(item.name), value: Math.abs(item.importance), label: formatMetric(Math.abs(item.importance)) }))
  if (items.length === 0) {
    return <p className="text-sm text-ink-3">Bu model için özellik önemi verisi yok.</p>
  }
  const max = Math.max(...items.map((i) => i.value))
  return (
    <div className="w-full" style={{ height: 24 + items.length * 32 }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={items} layout="vertical" margin={{ top: 0, right: 56, bottom: 0, left: 0 }}>
          <CartesianGrid horizontal={false} stroke={AXIS.grid} />
          <XAxis type="number" domain={[0, Math.max(max * 1.1, 0.01)]} hide />
          <YAxis type="category" dataKey="name" tick={{ ...AXIS.tick, fill: '#4a5563', fontSize: 13 }} tickLine={false} axisLine={false} width={170} interval={0} />
          <Tooltip cursor={{ fill: 'rgba(21,32,43,0.04)' }} content={makeTooltip(formatMetric)} />
          <Bar dataKey="value" name="Önem" fill={SERIES_SINGLE} maxBarSize={16} radius={[0, 4, 4, 0]} isAnimationActive={false}>
            <LabelList dataKey="label" position="right" fill="#15202b" fontSize={12} />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

