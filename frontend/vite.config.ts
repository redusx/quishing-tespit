/// <reference types="vitest/config" />
import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import basicSsl from '@vitejs/plugin-basic-ssl'

export default defineConfig(({ mode }) => {
  // Yalnızca geliştirme sunucusunun proxy hedefi için okunur; tarayıcıya gönderilmez.
  const env = loadEnv(mode, process.cwd(), '')
  const backendTarget = env.BACKEND_PROXY_TARGET || 'http://127.0.0.1:8000'

  return {
    // `npm run dev:telefon`: canlı kamera telefonda yalnızca https ile açılır; sertifika kendinden imzalıdır.
    plugins: [react(), tailwindcss(), ...(mode === 'telefon' ? [basicSsl()] : [])],
    // zxing-wasm kendi .wasm dosyasını yükler; ön paketleme bunu bozmasın.
    optimizeDeps: { exclude: ['zxing-wasm'] },
    server: {
      port: 5173,
      proxy: {
        '/api': { target: backendTarget, changeOrigin: true },
      },
    },
    test: {
      environment: 'jsdom',
      setupFiles: './src/test/setup.ts',
      include: ['src/**/*.test.{ts,tsx}'],
      css: false,
      restoreMocks: true,
    },
  }
})
