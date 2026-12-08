import { useCallback, useState } from 'react'
import type { AnalysisResult } from '../api/types'
import { addToHistory, clearHistory, loadHistory, removeFromHistory } from './historyStore'

export function useHistory() {
  const [entries, setEntries] = useState<AnalysisResult[]>(() => loadHistory())

  const add = useCallback((result: AnalysisResult) => setEntries(addToHistory(result)), [])
  const remove = useCallback((id: string) => setEntries(removeFromHistory(id)), [])
  const clear = useCallback(() => {
    clearHistory()
    setEntries([])
  }, [])

  return { entries, add, remove, clear }
}
