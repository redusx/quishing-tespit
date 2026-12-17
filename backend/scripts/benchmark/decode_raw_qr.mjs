// Usage: node decode_raw_qr.mjs QR.u8 N SIZE OUT.jsonl — decodes N binary SIZExSIZE QR matrices (1=light) locally.
import { readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
const NM = fileURLToPath(new URL('../../../frontend/node_modules/', import.meta.url))
import { readBarcodes, prepareZXingModule } from '../../../frontend/node_modules/zxing-wasm/dist/es/reader/index.js'
await prepareZXingModule({ overrides: { wasmBinary: readFileSync(NM + 'zxing-wasm/dist/reader/zxing_reader.wasm') }, fireImmediately: true })
const [file, nStr, sStr, out] = process.argv.slice(2)
const buf = readFileSync(file), N = +nStr, S = +sStr, Q = 4, K = 4, W = (S + 2 * Q) * K
const lines = []
for (let i = 0; i < N; i++) {
  const data = new Uint8ClampedArray(W * W * 4).fill(255)
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    if (buf[i * S * S + y * S + x]) continue
    for (let dy = 0; dy < K; dy++) for (let dx = 0; dx < K; dx++) {
      const o = (((y + Q) * K + dy) * W + (x + Q) * K + dx) * 4
      data[o] = data[o + 1] = data[o + 2] = 0
    }
  }
  let text = null
  try {
    const r = await readBarcodes({ data, width: W, height: W, colorSpace: 'srgb' }, { formats: ['QRCode'], tryHarder: true, maxNumberOfSymbols: 1 })
    if (r.length && r[0].isValid) text = r[0].text
  } catch (e) { text = null }
  lines.push(JSON.stringify({ i, text }))
}
writeFileSync(out, lines.join('\n') + '\n')
