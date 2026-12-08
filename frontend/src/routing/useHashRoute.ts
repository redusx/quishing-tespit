import { useEffect, useState } from 'react'

export type Route = 'analyze' | 'metrics' | 'history'

export const ROUTE_PATHS: Record<Route, string> = {
  analyze: '#/',
  metrics: '#/performans',
  history: '#/gecmis',
}

function routeFromHash(hash: string): Route {
  if (hash.startsWith('#/performans')) return 'metrics'
  if (hash.startsWith('#/gecmis')) return 'history'
  return 'analyze'
}

/** Üç sayfalık uygulama için bağımlılıksız, hash tabanlı yönlendirme */
export function useHashRoute(): Route {
  const [route, setRoute] = useState<Route>(() => routeFromHash(window.location.hash))
  useEffect(() => {
    const onChange = () => {
      setRoute(routeFromHash(window.location.hash))
      window.scrollTo({ top: 0 })
    }
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])
  return route
}
