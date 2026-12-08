import { prepareZXingModule, readBarcodes, type ReaderOptions } from 'zxing-wasm/reader'
import wasmUrl from 'zxing-wasm/reader/zxing_reader.wasm?url'

/**
 * QR çözümleme tamamen tarayıcıda yapılır (ZXing-C++ / WebAssembly).
 * Görsel hiçbir sunucuya gönderilmez. .wasm dosyası uygulamayla birlikte
 * paketlenir; harici bir CDN'den indirilmez.
 */

export class QrDecodeError extends Error {
  constructor(message: string, options?: { cause?: unknown }) {
    super(message, options)
    this.name = 'QrDecodeError'
  }
}

const READER_OPTIONS: ReaderOptions = {
  formats: ['QRCode'],
  tryHarder: true,
  // Bölünmüş veya iç içe QR saldırılarında görselde birden fazla kod olabilir.
  maxNumberOfSymbols: 8,
}

let configured = false

/**
 * Çözücüyü yapılandırır. Tarayıcıda varsayılan olarak paketlenmiş .wasm kullanılır;
 * testler Node ortamında wasmBinary vererek bunu değiştirebilir.
 */
export function configureQrDecoder(overrides?: Record<string, unknown>): void {
  const options = {
    overrides: overrides ?? {
      locateFile: (path: string, prefix: string) => (path.endsWith('.wasm') ? wasmUrl : prefix + path),
    },
    fireImmediately: false,
  }
  prepareZXingModule(options as unknown as Parameters<typeof prepareZXingModule>[0])
  configured = true
}

function ensureConfigured(): void {
  if (!configured) configureQrDecoder()
}

/** Görseldeki tüm geçerli QR kodların metnini döndürür (tekrarlar ayıklanır). */
export async function decodeQrImage(input: Blob | ImageData | Uint8Array): Promise<string[]> {
  ensureConfigured()
  let results: Awaited<ReturnType<typeof readBarcodes>>
  try {
    results = await readBarcodes(input, READER_OPTIONS)
  } catch (cause) {
    throw new QrDecodeError('Görsel okunamadı. Dosya bozuk olabilir veya desteklenmeyen bir biçimde olabilir.', { cause })
  }
  const texts: string[] = results.filter((r) => r.isValid && r.text.trim().length > 0).map((r) => r.text)
  return [...new Set<string>(texts)]
}
