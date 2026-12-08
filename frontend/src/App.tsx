import { useMemo } from 'react'
import { createAnalyzer } from './api/analyzer'
import { useBackendHealth } from './api/useBackendHealth'
import { AppFooter } from './components/AppFooter'
import { AppHeader } from './components/AppHeader'
import { DemoBanner } from './components/DemoBanner'
import { config as defaultConfig, type AppConfig } from './config'
import { useHistory } from './history/useHistory'
import { AnalyzePage } from './pages/AnalyzePage'
import { HistoryPage } from './pages/HistoryPage'
import { MetricsPage } from './pages/MetricsPage'
import { useHashRoute } from './routing/useHashRoute'

export function App({ config = defaultConfig }: { config?: AppConfig }) {
  const route = useHashRoute()
  const backend = useBackendHealth(config)
  const history = useHistory()
  const analyzer = useMemo(() => createAnalyzer(config), [config])

  return (
    <div className="flex min-h-dvh flex-col">
      <a
        href="#ana-icerik"
        onClick={(event) => {
          event.preventDefault()
          document.getElementById('ana-icerik')?.focus()
        }}
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-[4px] focus:bg-surface focus:px-4 focus:py-2 focus:font-semibold"
      >
        İçeriğe geç
      </a>
      <AppHeader route={route} backend={backend} />
      {config.apiMode === 'demo' ? <DemoBanner /> : null}
      <main id="ana-icerik" tabIndex={-1} className="mx-auto w-full max-w-6xl flex-1 px-4 py-10 focus:outline-none sm:px-6 sm:py-14 lg:px-8">
        {route === 'analyze' ? <AnalyzePage analyzer={analyzer} config={config} onResult={history.add} /> : null}
        {route === 'metrics' ? <MetricsPage config={config} /> : null}
        {route === 'history' ? <HistoryPage entries={history.entries} remove={history.remove} clear={history.clear} /> : null}
      </main>
      <AppFooter />
    </div>
  )
}
