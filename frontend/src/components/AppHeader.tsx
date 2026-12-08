import type { BackendState } from '../api/useBackendHealth'
import { ROUTE_PATHS, type Route } from '../routing/useHashRoute'
import { FinderMark } from './FinderFrame'

const NAV: { route: Route; label: string }[] = [
  { route: 'analyze', label: 'Analiz' },
  { route: 'metrics', label: 'Model performansı' },
  { route: 'history', label: 'Geçmiş' },
]

export function AppHeader({ route, backend }: { route: Route; backend: BackendState }) {
  return (
    <header className="border-b border-rule bg-paper">
      <div className="mx-auto flex w-full max-w-6xl flex-wrap items-center gap-x-8 gap-y-3 px-4 py-4 sm:px-6 lg:px-8">
        <a href={ROUTE_PATHS.analyze} className="flex items-center gap-2.5 rounded-[2px]">
          <FinderMark className="size-[21px] text-accent" />
          <span className="text-[17px] font-bold tracking-[-0.015em] text-ink">Quishing Tespit</span>
          <span className="hidden text-sm text-ink-3 md:inline">Araştırma prototipi</span>
        </a>

        <nav aria-label="Ana menü" className="order-3 w-full sm:order-none sm:w-auto">
          <ul className="flex gap-1 sm:gap-2">
            {NAV.map((item) => {
              const current = item.route === route
              return (
                <li key={item.route}>
                  <a
                    href={ROUTE_PATHS[item.route]}
                    aria-current={current ? 'page' : undefined}
                    className={`inline-flex min-h-10 items-center rounded-[4px] px-2.5 text-[15px] font-medium transition-colors ${
                      current
                        ? 'text-ink underline decoration-accent decoration-2 underline-offset-[10px]'
                        : 'text-ink-2 hover:text-ink'
                    }`}
                  >
                    {item.label}
                  </a>
                </li>
              )
            })}
          </ul>
        </nav>

        <div className="ml-auto">
          <BackendStatus backend={backend} />
        </div>
      </div>
    </header>
  )
}

export function BackendStatus({ backend }: { backend: BackendState }) {
  if (backend.kind === 'demo') {
    return (
      <span
        data-testid="mode-badge"
        className="demo-hatch inline-flex items-center rounded-[3px] border border-caution-line px-2.5 py-1 text-sm font-semibold text-caution"
      >
        Demo modu
      </span>
    )
  }

  const { text, filled, title } = describe(backend)
  return (
    <span
      data-testid="mode-badge"
      title={title}
      className="inline-flex max-w-[16rem] items-center gap-2 rounded-[3px] border border-rule bg-surface px-2.5 py-1 text-sm font-medium text-ink-2"
    >
      <span
        aria-hidden="true"
        className={`size-2 shrink-0 rounded-[1px] border border-accent ${filled ? 'bg-accent' : 'bg-transparent'}`}
      />
      <span className="truncate">{text}</span>
    </span>
  )
}

function describe(backend: Exclude<BackendState, { kind: 'demo' }>): { text: string; filled: boolean; title?: string } {
  switch (backend.kind) {
    case 'checking':
      return { text: 'Model API’si kontrol ediliyor', filled: false }
    case 'ready': {
      const name = backend.health.model_name ?? 'Model'
      const version = backend.health.model_version ? ` v${backend.health.model_version}` : ''
      return { text: `${name}${version} hazır`, filled: true }
    }
    case 'no-model':
      return { text: 'API bağlı, model yüklenmedi', filled: false, title: backend.health.model_error ?? undefined }
    case 'unreachable':
      return { text: 'Model API’sine ulaşılamıyor', filled: false, title: backend.message }
  }
}
