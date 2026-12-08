import { describe, expect, it } from 'vitest'
import { classifyQrContent } from './contentType'

// Senaryo 2: QR koddan çıkan metnin türünün belirlenmesi
describe('classifyQrContent', () => {
  it.each([
    ['https://ornek.com.tr/menu', 'url'],
    ['http://192.168.0.5/giris', 'url'],
    ['www.ornek.com/kampanya', 'url'],
    ['ornek.com.tr', 'url'],
    ['WIFI:S:KafeAg;T:WPA;P:gizli123;;', 'wifi'],
    ['SMSTO:+905551112233:Merhaba', 'sms'],
    ['tel:+905551112233', 'phone'],
    ['mailto:destek@ornek.com', 'email'],
    ['BEGIN:VCARD\nVERSION:3.0\nFN:Ali\nEND:VCARD', 'contact'],
    ['geo:41.0082,28.9784', 'geo'],
    ['bitcoin:bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh', 'crypto'],
    ['market://details?id=com.ornek', 'other-scheme'],
    ['javascript:alert(1)', 'other-scheme'],
    ['Masa 12, afiyet olsun', 'text'],
  ])('%j -> %s', (text, type) => {
    expect(classifyQrContent(text).type).toBe(type)
  })

  it('Wi-Fi parolasını ekranda maskeler', () => {
    const content = classifyQrContent('WIFI:S:KafeAg;T:WPA;P:gizli123;;')
    expect(content.display).not.toContain('gizli123')
    expect(content.display).toContain('S:KafeAg')
  })

  it('her tür için kullanıcıya bir not verir', () => {
    expect(classifyQrContent('tel:+905551112233').note.length).toBeGreaterThan(10)
  })
})
