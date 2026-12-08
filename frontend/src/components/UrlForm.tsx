import { useId, useState, type FormEvent } from 'react'
import { checkUrl } from '../lib/urlInput'
import { buttonPrimary } from './ui'

interface Props {
  busy: boolean
  onSubmit: (url: string) => void
}

export function UrlForm({ busy, onSubmit }: Props) {
  const inputId = useId()
  const errorId = useId()
  const hintId = useId()
  const [value, setValue] = useState('')
  const [error, setError] = useState<string | null>(null)

  const submit = (event: FormEvent) => {
    event.preventDefault()
    const check = checkUrl(value)
    if (!check.ok) {
      setError(check.message)
      return
    }
    setError(null)
    onSubmit(value)
  }

  return (
    <form onSubmit={submit} noValidate aria-label="Bağlantı analizi">
      <label htmlFor={inputId} className="text-[15px] font-semibold text-ink">
        Bağlantıyı elle girin
      </label>
      <p id={hintId} className="mt-1 text-sm text-ink-3">
        QR kod okuyucunuzun gösterdiği adresi yapıştırın. Adres açılmaz.
      </p>
      <div className="mt-3 flex flex-col gap-3 sm:flex-row">
        <input
          id={inputId}
          type="text"
          inputMode="url"
          autoComplete="off"
          autoCorrect="off"
          autoCapitalize="none"
          spellCheck={false}
          placeholder="https://ornek.com.tr/giris"
          value={value}
          onChange={(event) => {
            setValue(event.target.value)
            if (error) setError(null)
          }}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? `${hintId} ${errorId}` : hintId}
          className="url-text min-h-11 w-full min-w-0 flex-1 rounded-[4px] border border-rule-strong bg-surface px-3 py-2.5 text-[15px] text-ink placeholder:text-ink-3/70 focus:border-accent focus:outline-none focus-visible:outline-2 focus-visible:outline-accent aria-[invalid=true]:border-danger"
        />
        <button type="submit" className={buttonPrimary} disabled={busy}>
          Analiz et
        </button>
      </div>
      {error ? (
        <p id={errorId} role="alert" className="mt-2 text-sm font-medium text-danger">
          {error}
        </p>
      ) : null}
    </form>
  )
}
