import { describe, expect, it } from 'vitest'
import { makeResult } from '../test/fixtures'
import { addToHistory, clearHistory, HISTORY_KEY, HISTORY_LIMIT, loadHistory, removeFromHistory } from './historyStore'

describe('analiz geçmişi (localStorage)', () => {
  it('sonuçları en yenisi başta olacak şekilde saklar', () => {
    addToHistory(makeResult({ id: 'a' }))
    addToHistory(makeResult({ id: 'b' }))
    expect(loadHistory().map((r) => r.id)).toEqual(['b', 'a'])
  })

  it(`en fazla ${HISTORY_LIMIT} kayıt tutar`, () => {
    for (let i = 0; i < HISTORY_LIMIT + 5; i += 1) addToHistory(makeResult({ id: `id-${i}` }))
    const entries = loadHistory()
    expect(entries).toHaveLength(HISTORY_LIMIT)
    expect(entries[0].id).toBe(`id-${HISTORY_LIMIT + 4}`)
  })

  it('kayıt silebilir ve tümünü temizleyebilir', () => {
    addToHistory(makeResult({ id: 'a' }))
    addToHistory(makeResult({ id: 'b' }))
    expect(removeFromHistory('a').map((r) => r.id)).toEqual(['b'])
    clearHistory()
    expect(loadHistory()).toEqual([])
  })

  it('bozuk veya elle değiştirilmiş veride çökmez', () => {
    window.localStorage.setItem(HISTORY_KEY, '{bozuk json')
    expect(loadHistory()).toEqual([])
    window.localStorage.setItem(HISTORY_KEY, JSON.stringify([{ id: 1 }, makeResult({ id: 'gecerli' })]))
    expect(loadHistory().map((r) => r.id)).toEqual(['gecerli'])
  })

  it('demo kaynağını korur', () => {
    addToHistory(makeResult({ id: 'd', source: 'demo' }))
    expect(loadHistory()[0].source).toBe('demo')
  })
})
