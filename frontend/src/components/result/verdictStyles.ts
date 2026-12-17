import type { Verdict } from '../../api/types'

export interface VerdictStyle {
  title: string
  description: string
  /** Başlık bandı */
  band: string
  /** Vurgu metni */
  text: string
  /** Olasılık çubuğunun dolgusu */
  fill: string
  /** Olasılık çubuğunun zemini */
  track: string
}

export const VERDICT_STYLES: Record<Verdict, VerdictStyle> = {
  malicious: {
    title: 'Zararlı olabilir',
    description: 'Model bu bağlantıyı oltalama veya zararlı içerikle ilişkili buldu. Bağlantıyı açmamanız önerilir.',
    band: 'bg-danger-soft border-danger-line',
    text: 'text-danger',
    fill: 'bg-danger',
    track: 'bg-danger-line/60',
  },
  benign: {
    title: 'Normal görünüyor',
    description: 'Model belirgin bir risk bulmadı. Yine de giriş bilgisi veya ödeme isteyen sayfalarda adresi kontrol edin.',
    band: 'bg-safe-soft border-safe-line',
    text: 'text-safe',
    fill: 'bg-safe',
    track: 'bg-safe-line/60',
  },
  uncertain: {
    title: 'Şüpheli',
    description:
      'Model bu bağlantıda risk görüyor ama zararlı demek için yeterince emin değil. Açmadan önce kaynağını başka bir yoldan doğrulayın; giriş bilgisi veya ödeme girmeyin.',
    band: 'bg-caution-soft border-caution-line',
    text: 'text-caution',
    fill: 'bg-caution',
    track: 'bg-caution-line/60',
  },
}
