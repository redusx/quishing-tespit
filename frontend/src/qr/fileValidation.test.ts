import { describe, expect, it } from 'vitest'
import { checkImageFile, sniffImageType } from './fileValidation'

const MB = 1024 * 1024

describe('checkImageFile', () => {
  it.each([
    ['qr.png', 'image/png'],
    ['qr.JPG', 'image/jpeg'],
    ['qr.jpeg', 'image/jpeg'],
    ['qr.webp', 'image/webp'],
    ['yapistirilan', 'image/png'],
  ])('%s (%s) kabul edilir', (name, type) => {
    expect(checkImageFile({ name, type, size: 1000 }, 5 * MB)).toEqual({ ok: true })
  })

  it.each([
    ['qr.gif', 'image/gif'],
    ['qr.svg', 'image/svg+xml'],
    ['qr.pdf', 'application/pdf'],
    ['qr.png.exe', 'image/png'],
  ])('%s (%s) reddedilir', (name, type) => {
    const check = checkImageFile({ name, type, size: 1000 }, 5 * MB)
    expect(check.ok).toBe(false)
    expect(!check.ok && check.problem).toBe('unsupported-type')
  })

  it('sınırı aşan dosyayı reddeder', () => {
    const check = checkImageFile({ name: 'buyuk.png', type: 'image/png', size: 6 * MB }, 5 * MB)
    expect(!check.ok && check.problem).toBe('too-large')
  })

  it('boş dosyayı reddeder', () => {
    const check = checkImageFile({ name: 'bos.png', type: 'image/png', size: 0 }, 5 * MB)
    expect(!check.ok && check.problem).toBe('empty')
  })
})

describe('sniffImageType', () => {
  it('PNG imzasını tanır', async () => {
    const blob = new Blob([new Uint8Array([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a])])
    expect(await sniffImageType(blob)).toBe('png')
  })

  it('uzantısı değiştirilmiş metin dosyasını yakalar', async () => {
    expect(await sniffImageType(new Blob(['merhaba dünya']))).toBeNull()
  })
})
