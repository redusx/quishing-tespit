import { useEffect } from 'react'
import { useCameraScanner } from '../qr/useCameraScanner'
import { FinderFrame } from './FinderFrame'
import { Spinner } from './icons'
import { buttonSecondary } from './ui'

interface Props {
  onDetected: (texts: string[]) => void
  onClose: () => void
}

/** Kameradan canlı QR tarama. Kareler yalnızca tarayıcıda işlenir. */
export function CameraPanel({ onDetected, onClose }: Props) {
  const { videoRef, status, message, start, stop } = useCameraScanner(onDetected)

  useEffect(() => {
    void start()
    return () => stop()
  }, [start, stop])

  const failed = status === 'denied' || status === 'unavailable' || status === 'error'

  return (
    <div className="relative overflow-hidden rounded-[6px] border border-rule bg-ink" data-testid="camera-panel">
      <div className="relative aspect-[4/3] w-full">
        <video ref={videoRef} className="absolute inset-0 size-full object-cover" playsInline muted />
        {!failed ? <FinderFrame active={false} /> : null}

        {status === 'starting' ? (
          <div className="absolute inset-0 grid place-items-center text-white">
            <span className="inline-flex items-center gap-2 text-sm font-medium">
              <Spinner className="border-white border-r-transparent" />
              Kamera açılıyor
            </span>
          </div>
        ) : null}

        {failed ? (
          <div className="absolute inset-0 grid place-items-center bg-surface px-8 text-center">
            <div>
              <p className="font-semibold text-ink">Kamera kullanılamıyor</p>
              <p className="mt-2 max-w-[40ch] text-sm text-ink-2">{message}</p>
            </div>
          </div>
        ) : null}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-rule bg-surface px-4 py-3">
        <p className="text-sm text-ink-2" aria-live="polite">
          {status === 'scanning' ? 'QR kodu çerçevenin içine getirin. Bulunduğunda tarama kendiliğinden durur.' : null}
          {status === 'starting' ? 'Tarayıcı kamera izni isteyebilir.' : null}
          {failed ? 'Bunun yerine görseli dosya olarak yükleyebilirsiniz.' : null}
        </p>
        <button type="button" className={buttonSecondary} onClick={onClose}>
          {failed ? 'Geri dön' : 'Taramayı durdur'}
        </button>
      </div>
    </div>
  )
}
