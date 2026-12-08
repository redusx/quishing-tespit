import QRCode from 'qrcode'
import type { Page } from '@playwright/test'

/** Testte kullanılacak QR görselini bellekte üretir (diske yazmaya gerek yok). */
export async function qrPngFile(text: string, name = 'qr.png') {
  const buffer = await QRCode.toBuffer(text, { type: 'png', width: 320, margin: 4 })
  return { name, mimeType: 'image/png', buffer }
}

/** Sayfada yatay kaydırma olup olmadığını ölçer */
export async function horizontalOverflow(page: Page): Promise<number> {
  return page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
}
