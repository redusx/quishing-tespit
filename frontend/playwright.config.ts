import { defineConfig, devices } from '@playwright/test'

/**
 * Uçtan uca testler gerçek bir tarayıcıda, DEMO modunda çalışır (backend gerekmez).
 * İlk kullanımda tarayıcıyı indirmek için:  npx playwright install chromium
 * Sistemde kurulu Chrome'u kullanmak için:   PW_CHANNEL=chrome npm run test:e2e
 */
const PORT = 5174
const channel = process.env.PW_CHANNEL || undefined

export default defineConfig({
  testDir: './e2e',
  timeout: 30_000,
  fullyParallel: true,
  reporter: [['list']],
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    trace: 'retain-on-failure',
    channel,
  },
  projects: [
    { name: 'masaustu', use: { ...devices['Desktop Chrome'], channel } },
    // Senaryo 10: Mobil ekran (Pixel 7, Chromium tabanlı)
    { name: 'mobil', use: { ...devices['Pixel 7'], channel } },
  ],
  webServer: {
    command: `npm run dev -- --port ${PORT} --strictPort --host 127.0.0.1`,
    url: `http://127.0.0.1:${PORT}`,
    reuseExistingServer: !process.env.CI,
    timeout: 60_000,
    env: { VITE_API_MODE: 'demo' },
  },
})
