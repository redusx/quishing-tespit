import type { Analyzer } from './analyzer'
import type { AnalyzeResponse } from './schemas'

/**
 * DEMO MODU — Bu dosya bir makine öğrenmesi modeli DEĞİLDİR.
 *
 * Backend hazır olmadan arayüzü denemek için birkaç sabit kuralla sahte yanıt üretir.
 * Kurallar bilerek basit tutulmuştur ve her durumu (zararlı / normal / belirsiz)
 * tetiklemeyi kolaylaştırır:
 *
 *   - Sunucu adı IP adresiyse                                  -> zararlı
 *   - Adreste giris, login, dogrula, verify, hesap, sifre,
 *     odeme, guncelle gibi kelimeler varsa                      -> zararlı
 *   - Uzantı .xyz, .top, .click, .zip, .icu, .rest ise        -> zararlı
 *   - bit.ly, t.co, tinyurl.com gibi kısaltma servisleriyse    -> belirsiz
 *   - Diğer tüm adresler                                       -> normal
 *
 * Arayüz bu yanıtları her yerde "Demo" olarak işaretler.
 */

export const DEMO_MODEL_NAME = 'Demo kuralları (model değil)'
export const DEMO_MODEL_VERSION = 'demo'

const KEYWORDS = ['giris', 'login', 'signin', 'dogrula', 'verify', 'hesap', 'account', 'sifre', 'password', 'odeme', 'payment', 'guncelle', 'update', 'secure']
const RISKY_TLDS = ['xyz', 'top', 'click', 'zip', 'icu', 'rest', 'cam', 'mov']
const SHORTENERS = ['bit.ly', 't.co', 'tinyurl.com', 'rb.gy', 'cutt.ly', 'is.gd', 'ow.ly', 'shorturl.at', 'tiny.cc', 'qrco.de']
const DEMO_DELAY_MS = 450

function simpleHash(text: string): number {
  let hash = 0
  for (let i = 0; i < text.length; i += 1) hash = (hash * 31 + text.charCodeAt(i)) >>> 0
  return hash
}

function isIpHost(host: string): boolean {
  return /^\d{1,3}(\.\d{1,3}){3}$/.test(host) || host.startsWith('[')
}

export function demoRespond(url: string): AnalyzeResponse {
  const parsed = new URL(url)
  const host = parsed.hostname.toLowerCase()
  const lower = url.toLowerCase()
  const tld = host.split('.').pop() ?? ''
  const keywordCount = KEYWORDS.filter((k) => lower.includes(k)).length
  const isIp = isIpHost(host)
  const isShortener = SHORTENERS.some((s) => host === s || host.endsWith(`.${s}`))
  const jitter = (simpleHash(url) % 70) / 1000 // 0.000–0.069, aynı URL için hep aynı

  let prediction: AnalyzeResponse['prediction']
  let probability: number
  if (isIp) {
    prediction = 'malicious'
    probability = 0.9 + jitter / 2
  } else if (keywordCount > 0) {
    prediction = 'malicious'
    probability = Math.min(0.97, 0.78 + keywordCount * 0.05 + jitter)
  } else if (RISKY_TLDS.includes(tld)) {
    prediction = 'malicious'
    probability = 0.72 + jitter
  } else if (isShortener) {
    prediction = 'uncertain'
    probability = 0.48 + jitter / 3
  } else {
    prediction = 'benign'
    probability = 0.04 + jitter
  }

  const specialChars = (url.match(/[^a-z0-9]/gi) ?? []).length
  const features = {
    url_length: url.length,
    domain_length: host.length,
    subdomain_count: Math.max(0, host.split('.').length - 2),
    has_ip_address: isIp,
    has_https: parsed.protocol === 'https:',
    special_character_count: specialChars,
    suspicious_keyword_count: keywordCount,
    is_shortener: isShortener,
  }

  return {
    prediction,
    malicious_probability: Number(probability.toFixed(3)),
    threshold: 0.5,
    model_name: DEMO_MODEL_NAME,
    model_version: DEMO_MODEL_VERSION,
    features,
    top_features: [
      { name: 'suspicious_keyword_count', importance: keywordCount > 0 ? 0.31 : -0.12 },
      { name: 'has_ip_address', importance: isIp ? 0.27 : -0.04 },
      { name: 'url_length', importance: url.length > 60 ? 0.14 : -0.06 },
      { name: 'is_shortener', importance: isShortener ? 0.11 : -0.02 },
    ].sort((a, b) => Math.abs(b.importance) - Math.abs(a.importance)),
    explanation_type: 'local',
  }
}

export function createDemoAnalyzer(delayMs = DEMO_DELAY_MS): Analyzer {
  return {
    source: 'demo',
    analyze(url, signal) {
      return new Promise((resolve, reject) => {
        const timer = setTimeout(() => resolve(demoRespond(url)), delayMs)
        signal?.addEventListener(
          'abort',
          () => {
            clearTimeout(timer)
            reject(new DOMException('İstek iptal edildi.', 'AbortError'))
          },
          { once: true },
        )
      })
    },
  }
}
