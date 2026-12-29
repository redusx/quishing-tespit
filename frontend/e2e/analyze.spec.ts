import { expect, test } from '@playwright/test'
import { horizontalOverflow, qrPngFile } from './helpers'

test.describe('QR analizi (demo modu, gerçek tarayıcı)', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/')
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('Okutmadan önce kontrol edin')
  })

  // Senaryo 1 ve 2: Geçerli QR görseli yüklenir, URL çözülür
  test('QR görselini tarayıcıda çözer ve bağlantıyı analiz eder', async ({ page }) => {
    const requests: string[] = []
    page.on('request', (request) => requests.push(request.url()))

    await page.getByTestId('qr-file-input').setInputFiles(await qrPngFile('https://giris.ornekbank-dogrula.xyz/hesap?id=8f3a'))

    const panel = page.getByTestId('result-panel')
    await expect(panel).toBeVisible()
    await expect(page.getByTestId('analyzed-url')).toHaveText('https://giris.ornekbank-dogrula.xyz/hesap?id=8f3a')
    await expect(page.getByTestId('registrable-domain')).toHaveText('ornekbank-dogrula.xyz')
    await expect(page.getByTestId('verdict-title')).toHaveText('Zararlı olabilir')
    await expect(panel).toHaveAttribute('data-source', 'demo')
    await expect(page.getByTestId('demo-result-label')).toBeVisible()

    // Güvenlik: QR'daki adrese hiçbir istek gitmemeli, görsel de bir sunucuya yüklenmemeli
    expect(requests.some((url) => url.includes('ornekbank-dogrula'))).toBe(false)
    expect(requests.every((url) => url.startsWith('http://127.0.0.1') || url.startsWith('blob:') || url.startsWith('data:'))).toBe(true)
  })

  test('normal bir bağlantıyı yeşil sonuçla gösterir', async ({ page }) => {
    await page.getByTestId('qr-file-input').setInputFiles(await qrPngFile('https://ornek.com.tr/menu'))
    await expect(page.getByTestId('result-panel')).toHaveAttribute('data-verdict', 'benign')
    await expect(page.getByTestId('verdict-title')).toHaveText('Normal görünüyor')
  })

  test('URL olmayan QR içeriğini modele göndermeden açıklar', async ({ page }) => {
    await page.getByTestId('qr-file-input').setInputFiles(await qrPngFile('WIFI:S:KafeAg;T:WPA;P:gizli123;;'))
    const panel = page.getByTestId('non-url-panel')
    await expect(panel).toHaveAttribute('data-content-type', 'wifi')
    await expect(panel).not.toContainText('gizli123')
  })

  // Senaryo 3: Okunamayan görsel
  test('QR içermeyen görselde anlaşılır hata gösterir', async ({ page }) => {
    const blank = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==', 'base64')
    await page.getByTestId('qr-file-input').setInputFiles({ name: 'bos.png', mimeType: 'image/png', buffer: blank })
    await expect(page.getByTestId('error-panel')).toContainText('Görselde QR kod bulunamadı')
  })

  test('uzantısı değiştirilmiş dosyayı reddeder', async ({ page }) => {
    await page.getByTestId('qr-file-input').setInputFiles({ name: 'sahte.png', mimeType: 'image/png', buffer: Buffer.from('bu bir görsel değil') })
    await expect(page.getByTestId('error-panel')).toContainText('Bu dosya bir görsel değil')
  })

  test('desteklenmeyen dosya türünü reddeder', async ({ page }) => {
    await page.getByTestId('qr-file-input').setInputFiles({ name: 'qr.gif', mimeType: 'image/gif', buffer: Buffer.from('GIF89a') })
    await expect(page.getByTestId('error-panel')).toContainText('Bu dosya yüklenemez')
  })

  // Senaryo 4: Geçersiz URL
  test('geçersiz bağlantıyı form altında bildirir', async ({ page }) => {
    await page.getByLabel('Bağlantıyı elle girin').fill('javascript:alert(1)')
    await page.getByRole('button', { name: 'Analiz et' }).click()
    await expect(page.getByRole('alert')).toContainText('Yalnızca http:// veya https://')
    await expect(page.getByTestId('empty-result')).toBeVisible()
  })

  test('elle girilen bağlantıyı analiz eder ve geçmişe ekler', async ({ page }) => {
    await page.getByLabel('Bağlantıyı elle girin').fill('bit.ly/3abcde')
    await page.getByRole('button', { name: 'Analiz et' }).click()
    await expect(page.getByTestId('result-panel')).toHaveAttribute('data-verdict', 'uncertain')

    await page.getByRole('link', { name: 'Geçmiş' }).click()
    await expect(page.getByTestId('history-list')).toContainText('bit.ly')
    await expect(page.getByTestId('history-list')).toContainText('Demo')
  })
})

// Senaryo 10: Mobil ekranlarda düzgün görüntüleme
test.describe('duyarlı yerleşim', () => {
  for (const path of ['/', '/#/performans', '/#/gecmis']) {
    test(`${path} sayfasında yatay taşma yok`, async ({ page }) => {
      await page.goto(path)
      await page.waitForLoadState('networkidle')
      expect(await horizontalOverflow(page)).toBeLessThanOrEqual(0)
    })
  }

  test('mobilde sonuç, yükleme alanının altında görünür', async ({ page, isMobile }) => {
    test.skip(!isMobile, 'Yalnızca mobil projede')
    await page.goto('/')
    await page.getByTestId('qr-file-input').setInputFiles(await qrPngFile('https://ornek.com.tr/menu'))
    const panel = page.getByTestId('result-panel')
    await expect(panel).toBeVisible()
    const dropzone = await page.getByTestId('qr-dropzone').boundingBox()
    const result = await panel.boundingBox()
    expect(result && dropzone && result.y > dropzone.y).toBe(true)
    expect(await horizontalOverflow(page)).toBeLessThanOrEqual(0)
  })
})

test('model performansı sayfası demo verisini açıkça işaretler', async ({ page }) => {
  await page.goto('/#/performans')
  await expect(page.getByTestId('demo-metrics-banner')).toBeVisible()
  await expect(page.getByTestId('model-comparison')).toContainText('Random Forest')
  await expect(page.getByTestId('confusion-matrix')).toBeVisible()
})
