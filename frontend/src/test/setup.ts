import '@testing-library/jest-dom/vitest'
import { afterEach, vi } from 'vitest'
import { cleanup } from '@testing-library/react'

afterEach(() => {
  cleanup()
  if (typeof window !== 'undefined') {
    if (typeof window.localStorage?.clear === 'function') window.localStorage.clear()
    window.location.hash = ''
  }
})

// jsdom bu tarayıcı API'lerini içermez (veya Node 25'te localStorage stub'ı eksiktir); güvenli karşılıklar sağlanır.
if (typeof window !== 'undefined') {
  if (typeof window.localStorage?.clear !== 'function') {
    const store = new Map<string, string>()
    const memoryStorage: Storage = {
      get length() {
        return store.size
      },
      clear: () => store.clear(),
      getItem: (key) => store.get(key) ?? null,
      key: (index) => Array.from(store.keys())[index] ?? null,
      removeItem: (key) => {
        store.delete(key)
      },
      setItem: (key, value) => {
        store.set(key, String(value))
      },
    }
    Object.defineProperty(window, 'localStorage', { value: memoryStorage, configurable: true })
    Object.defineProperty(globalThis, 'localStorage', { value: memoryStorage, configurable: true })
  }
  window.scrollTo = vi.fn() as unknown as typeof window.scrollTo
  if (!window.matchMedia) {
    window.matchMedia = ((query: string) => ({
      matches: false,
      media: query,
      onchange: null,
      addEventListener: () => {},
      removeEventListener: () => {},
      addListener: () => {},
      removeListener: () => {},
      dispatchEvent: () => false,
    })) as unknown as typeof window.matchMedia
  }
  if (!URL.createObjectURL) {
    URL.createObjectURL = () => 'blob:test'
    URL.revokeObjectURL = () => {}
  }
  if (!('ResizeObserver' in window)) {
    class ResizeObserverStub {
      observe() {}
      unobserve() {}
      disconnect() {}
    }
    ;(window as unknown as { ResizeObserver: unknown }).ResizeObserver = ResizeObserverStub
  }
}
