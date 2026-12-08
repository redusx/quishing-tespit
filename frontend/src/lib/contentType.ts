/**
 * QR kodun içindeki metnin türünü belirler.
 * Yalnızca "url" türündeki içerik model ile analiz edilir; diğerleri için
 * kullanıcıya genel bir bilgi gösterilir (bu bilgi model değerlendirmesi değildir).
 */
export type QrContentType =
  | 'url'
  | 'wifi'
  | 'sms'
  | 'phone'
  | 'email'
  | 'contact'
  | 'geo'
  | 'calendar'
  | 'crypto'
  | 'other-scheme'
  | 'text'

export interface QrContent {
  type: QrContentType
  /** Kullanıcıya gösterilen tür adı */
  label: string
  /** Analiz edilecek veya gösterilecek metin. Wi-Fi parolası maskelenir. */
  display: string
  /** Ham metin. Ekrana yazdırılmaz; yalnızca url türünde analiz için kullanılır. */
  raw: string
  /** Bu tür içerik için genel güvenlik notu */
  note: string
}

const LABELS: Record<QrContentType, string> = {
  url: 'Web bağlantısı',
  wifi: 'Wi-Fi ağ bilgisi',
  sms: 'SMS gönderme isteği',
  phone: 'Telefon numarası',
  email: 'E-posta gönderme isteği',
  contact: 'Kişi kartı',
  geo: 'Konum',
  calendar: 'Takvim etkinliği',
  crypto: 'Kripto para ödeme adresi',
  'other-scheme': 'Uygulama veya özel bağlantı',
  text: 'Düz metin',
}

const NOTES: Record<QrContentType, string> = {
  url: 'Bağlantı model ile analiz edilecek.',
  wifi: 'Tanımadığınız bir yerdeki QR ile ağa bağlanmayın. Saldırganlar sahte erişim noktalarıyla trafiğinizi izleyebilir.',
  sms: 'QR kod hazır bir SMS gönderdirmek istiyor. Alıcı numara ücretli bir hat olabilir; göndermeden önce numarayı ve metni kontrol edin.',
  phone: 'Bu numarayı aramadan önce kurumun resmî iletişim bilgileriyle karşılaştırın.',
  email: 'Hazır bir e-posta oluşturuluyor. Alıcı adresini ve içeriği göndermeden önce kontrol edin.',
  contact: 'Kişi kartı rehberinize kaydedilebilir. Kendini banka veya kurum olarak tanıtan kartlara dikkat edin.',
  geo: 'QR kod bir konum içeriyor. Bu tür içerik genellikle zararsızdır.',
  calendar: 'Takvim etkinliğindeki bağlantı ve açıklamalara dikkat edin.',
  crypto: 'Ödeme adresi değiştirilmiş olabilir. Kripto ödemeleri geri alınamaz; adresi satıcının resmî kanalından doğrulayın.',
  'other-scheme': 'Bu bağlantı bir uygulamayı açmaya çalışabilir. Kaynağını bilmiyorsanız açmayın.',
  text: 'QR kod düz metin içeriyor. Metinde bir bağlantı veya talimat varsa dikkatle okuyun.',
}

// Şemasız ama alan adına benzeyen içerik ("www.ornek.com.tr/menu" gibi)
const BARE_DOMAIN = /^(?:www\.)?[a-z0-9\u00a1-\uffff](?:[a-z0-9\u00a1-\uffff-]*[a-z0-9\u00a1-\uffff])?(?:\.[a-z0-9\u00a1-\uffff-]+)*\.[a-z\u00a1-\uffff]{2,}(?::\d+)?(?:[/?#]\S*)?$/i

function maskWifiPassword(text: string): string {
  // Wi-Fi QR biçimi: WIFI:S:<ağ>;T:<tür>;P:<parola>;; — yalnızca P: alanı maskelenir
  return text.replace(/([:;]P:)((?:\\.|[^;])*)/, (_m, prefix: string, secret: string) =>
    secret.length > 0 ? `${prefix}${'•'.repeat(Math.min(secret.length, 12))}` : prefix,
  )
}

function detectType(text: string): QrContentType {
  if (/^https?:\/\//i.test(text)) return 'url'
  if (/^WIFI:/i.test(text)) return 'wifi'
  if (/^(SMSTO|SMS|MMSTO):/i.test(text)) return 'sms'
  if (/^tel:/i.test(text)) return 'phone'
  if (/^(mailto:|MATMSG:)/i.test(text)) return 'email'
  if (/^(BEGIN:VCARD|MECARD:)/i.test(text)) return 'contact'
  if (/^geo:/i.test(text)) return 'geo'
  if (/^BEGIN:(VEVENT|VCALENDAR)/i.test(text)) return 'calendar'
  if (/^(bitcoin|ethereum|litecoin|monero|bitcoincash|dogecoin|tron|solana):/i.test(text)) return 'crypto'
  if (!/\s/.test(text) && BARE_DOMAIN.test(text)) return 'url'
  if (/^[a-z][a-z0-9+.-]*:/i.test(text)) return 'other-scheme'
  return 'text'
}

export function classifyQrContent(rawText: string): QrContent {
  const raw = rawText.trim()
  const type = detectType(raw)
  return {
    type,
    label: LABELS[type],
    display: type === 'wifi' ? maskWifiPassword(raw) : raw,
    raw,
    note: NOTES[type],
  }
}
