import { describe, expect, it } from 'vitest'
import { checkUrl, MAX_URL_LENGTH } from './urlInput'

// Senaryo 4: Geçersiz URL girilmesi
describe('checkUrl', () => {
  it('geçerli https bağlantısını kabul eder ve bileşenlerine ayırır', () => {
    const check = checkUrl('https://giris.ornekbank.com.tr/hesap?id=1')
    expect(check.ok).toBe(true)
    if (!check.ok) return
    expect(check.parts.registrableDomain).toBe('ornekbank.com.tr')
    expect(check.parts.subdomain).toBe('giris')
    expect(check.parts.publicSuffix).toBe('com.tr')
    expect(check.parts.rest).toBe('/hesap?id=1')
    expect(check.schemeAdded).toBe(false)
  })

  it('şemasız alan adına https ekler', () => {
    const check = checkUrl('www.ornek.com/menu')
    expect(check.ok && check.url).toBe('https://www.ornek.com/menu')
    expect(check.ok && check.schemeAdded).toBe(true)
  })

  it('port içeren şemasız adresi şema sanmaz', () => {
    const check = checkUrl('ornek.com:8080/x')
    expect(check.ok && check.parts.port).toBe('8080')
  })

  it.each([
    ['', 'empty'],
    ['   ', 'empty'],
    ['javascript:alert(1)', 'unsupported-scheme'],
    ['data:text/html,<script>alert(1)</script>', 'unsupported-scheme'],
    ['ftp://ornek.com/dosya', 'unsupported-scheme'],
    ['mailto:kisi@ornek.com', 'unsupported-scheme'],
    ['https://ornek .com', 'whitespace'],
    ['https://ornek.com/\u200bgiris', 'whitespace'],
    ['https://', 'invalid'],
    ['sadece metin', 'whitespace'],
    ['https://localhost/giris', 'no-host'],
    ['https://' + 'a'.repeat(MAX_URL_LENGTH) + '.com', 'too-long'],
  ])('%j geçersiz sayılır (%s)', (input, problem) => {
    const check = checkUrl(input)
    expect(check.ok).toBe(false)
    if (check.ok) return
    expect(check.problem).toBe(problem)
    expect(check.message.length).toBeGreaterThan(0)
  })

  it('IP adresli bağlantıyı kabul eder ve IP olarak işaretler', () => {
    const check = checkUrl('http://192.168.1.10/login')
    expect(check.ok && check.parts.isIp).toBe(true)
    expect(check.ok && check.parts.registrableDomain).toBe('192.168.1.10')
  })

  it('Türkçe karakterli alan adını punycode olarak işaretler', () => {
    const check = checkUrl('https://türkiye-giriş.com/')
    expect(check.ok && check.parts.hasPunycode).toBe(true)
  })

  it('ters bölüyü tarayıcı gibi "/" yapmaz, metni olduğu gibi gönderir', () => {
    const check = checkUrl('paypal.com\\giris\\dogrula')
    expect(check.ok).toBe(true)
    if (check.ok) {
      expect(check.url).toBe('https://paypal.com\\giris\\dogrula')
      expect(check.parts.hostname).toBe('paypal.com')
    }
  })
})
