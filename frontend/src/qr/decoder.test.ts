// @vitest-environment node
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import QRCode from 'qrcode'
import { beforeAll, describe, expect, it } from 'vitest'
import { classifyQrContent } from '../lib/contentType'
import { configureQrDecoder, decodeQrImage } from './decoder'

const require = createRequire(import.meta.url)

beforeAll(() => {
  // Node ortamında .wasm dosyası doğrudan diskten verilir (tarayıcıda uygulamayla paketlenir).
  const wasmPath = require.resolve('zxing-wasm/reader/zxing_reader.wasm')
  configureQrDecoder({ wasmBinary: readFileSync(wasmPath) })
})

async function qrPng(text: string, width = 300): Promise<Uint8Array> {
  return new Uint8Array(await QRCode.toBuffer(text, { type: 'png', width, margin: 4, errorCorrectionLevel: 'M' }))
}

// 1x1 beyaz PNG: geçerli görsel, ama QR içermiyor
const BLANK_PNG = Uint8Array.from(
  Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==', 'base64'),
)

describe('QR çözücü (tarayıcıdaki ZXing-C++ motoru)', () => {
  // Senaryo 1: Geçerli QR kod görseli yüklenmesi
  it('geçerli bir QR görselini çözer', async () => {
    const texts = await decodeQrImage(await qrPng('https://ornek.com.tr/menu'))
    expect(texts).toEqual(['https://ornek.com.tr/menu'])
  })

  // Senaryo 2: QR koddan URL çözümlenmesi
  it('çözülen metinden URL türünü tanır', async () => {
    const [text] = await decodeQrImage(await qrPng('https://giris.ornekbank-dogrula.xyz/hesap?id=8f3a'))
    expect(classifyQrContent(text).type).toBe('url')
  })

  it('Türkçe karakter içeren içeriği bozmadan çözer', async () => {
    const texts = await decodeQrImage(await qrPng('Şubat ayı menüsü: çorba, ığdır kayısısı'))
    expect(texts[0]).toBe('Şubat ayı menüsü: çorba, ığdır kayısısı')
  })

  it('URL olmayan QR içeriğini de çözer (Wi-Fi)', async () => {
    const [text] = await decodeQrImage(await qrPng('WIFI:S:KafeAg;T:WPA;P:gizli123;;'))
    expect(classifyQrContent(text).type).toBe('wifi')
  })

  // Senaryo 3: Bozuk veya okunamayan QR görseli yüklenmesi
  it('QR içermeyen görselde boş liste döndürür', async () => {
    expect(await decodeQrImage(BLANK_PNG)).toEqual([])
  })

  it('yarısı kesilmiş (bozuk) PNG dosyasında hata verir veya kod bulamaz', async () => {
    const full = await qrPng('https://ornek.com')
    const truncated = full.slice(0, Math.floor(full.length / 3))
    const outcome = await decodeQrImage(truncated).catch((error: unknown) => error)
    if (Array.isArray(outcome)) expect(outcome).toEqual([])
    else expect((outcome as Error).name).toBe('QrDecodeError')
  })

  it('görsel olmayan veride hata verir veya kod bulamaz', async () => {
    const outcome = await decodeQrImage(new TextEncoder().encode('bu bir görsel değil')).catch((error: unknown) => error)
    if (Array.isArray(outcome)) expect(outcome).toEqual([])
    else expect((outcome as Error).name).toBe('QrDecodeError')
  })
})
