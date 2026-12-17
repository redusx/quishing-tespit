import { parse as parseDomain } from 'tldts'

/** Model sunucusuna gönderilecek en uzun URL. Backend'deki sınırla aynıdır. */
export const MAX_URL_LENGTH = 2048

/** Tarayıcıda ayrıştırılan URL bileşenleri. Bunlar model çıktısı değildir. */
export interface UrlParts {
  href: string
  protocol: 'http' | 'https'
  hostname: string
  port: string
  /** Kayıtlı alan adı, örn. "ornek.com.tr". IP adreslerinde hostname'in kendisidir. */
  registrableDomain: string
  subdomain: string
  publicSuffix: string
  /** Alan adından sonra gelen kısım: yol + sorgu + parça */
  rest: string
  isIp: boolean
  hasPunycode: boolean
}

export type UrlProblem = 'empty' | 'too-long' | 'whitespace' | 'unsupported-scheme' | 'invalid' | 'no-host'

export type UrlCheck =
  | { ok: true; url: string; parts: UrlParts; schemeAdded: boolean }
  | { ok: false; problem: UrlProblem; message: string }

const PROBLEM_MESSAGES: Record<UrlProblem, string> = {
  empty: 'Bir bağlantı girin.',
  'too-long': `Bağlantı en fazla ${MAX_URL_LENGTH} karakter olabilir.`,
  whitespace: 'Bağlantı boşluk veya görünmez karakter içeremez.',
  'unsupported-scheme': 'Yalnızca http:// veya https:// ile başlayan web bağlantıları analiz edilebilir.',
  invalid: 'Bu metin geçerli bir web bağlantısı değil. Örnek: https://ornek.com.tr/giris',
  'no-host': 'Bağlantıda bir alan adı veya IP adresi bulunamadı.',
}

function fail(problem: UrlProblem): UrlCheck {
  return { ok: false, problem, message: PROBLEM_MESSAGES[problem] }
}

// "ornek.com:8080/yol" gibi şemasız ama portlu girdiler şema sanılmasın.
const HOST_WITH_PORT = /^[\w.-]+\.[\w-]+:\d+(?:[/?#]|$)/i
const ANY_SCHEME = /^[a-z][a-z0-9+.-]*:/i
const HTTP_SCHEME = /^https?:\/\//i
// Boşluk, kontrol karakterleri ve sıfır genişlikli karakterler
const FORBIDDEN_CHARS = /[\s\u0000-\u001f\u007f\u200b-\u200f\u2028\u2029\u2060\ufeff]/

function isIpv4(host: string): boolean {
  const parts = host.split('.')
  return parts.length === 4 && parts.every((p) => /^\d{1,3}$/.test(p) && Number(p) <= 255)
}

/**
 * Kullanıcının girdiği veya QR koddan çıkan metni doğrular ve normalleştirir.
 * Ağ isteği yapmaz; yalnızca metni inceler.
 */
export function checkUrl(input: string): UrlCheck {
  const raw = input.trim()
  if (raw.length === 0) return fail('empty')
  if (raw.length > MAX_URL_LENGTH) return fail('too-long')
  if (FORBIDDEN_CHARS.test(raw)) return fail('whitespace')

  let candidate = raw
  let schemeAdded = false
  if (!HTTP_SCHEME.test(raw)) {
    if (ANY_SCHEME.test(raw) && !HOST_WITH_PORT.test(raw)) return fail('unsupported-scheme')
    candidate = `https://${raw}`
    schemeAdded = true
  }

  let parsed: URL
  try {
    parsed = new URL(candidate)
  } catch {
    return fail('invalid')
  }

  if (parsed.protocol !== 'http:' && parsed.protocol !== 'https:') return fail('unsupported-scheme')
  const hostname = parsed.hostname.toLowerCase()
  if (!hostname) return fail('no-host')

  const isIpv6 = hostname.startsWith('[') && hostname.endsWith(']')
  const isIp = isIpv6 || isIpv4(hostname)
  if (!isIp && !hostname.includes('.')) return fail('no-host')
  if (parsed.href.length > MAX_URL_LENGTH) return fail('too-long')

  // Tarayıcı ters bölüyü (\\) sessizce "/" yapar. Bu, oltalamada kullanılan bir gizleme yöntemi olduğu için
  // metin olduğu gibi gönderilir; backend bağlantıyı tarayıcının açacağı haliyle skorlar ve en az "şüpheli" der.
  const url = raw.includes('\\') ? candidate : parsed.href
  if (url.length > MAX_URL_LENGTH) return fail('too-long')
  return { ok: true, url, parts: describeUrl(parsed, isIp), schemeAdded }
}

function describeUrl(url: URL, isIp: boolean): UrlParts {
  const hostname = url.hostname.toLowerCase()
  const info = isIp ? null : parseDomain(hostname)
  const registrableDomain = isIp ? hostname : info?.domain ?? hostname
  const subdomain = isIp ? '' : info?.subdomain ?? ''
  const rest = `${url.pathname === '/' && !url.search && !url.hash ? '' : url.pathname}${url.search}${url.hash}`

  return {
    href: url.href,
    protocol: url.protocol === 'http:' ? 'http' : 'https',
    hostname,
    port: url.port,
    registrableDomain,
    subdomain,
    publicSuffix: isIp ? '' : info?.publicSuffix ?? '',
    rest,
    isIp,
    hasPunycode: hostname.split('.').some((label) => label.startsWith('xn--')),
  }
}
