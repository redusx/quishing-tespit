import { useRef, useState, type DragEvent } from 'react'
import { ACCEPT_ATTRIBUTE } from '../qr/fileValidation'
import { FinderFrame } from './FinderFrame'
import { CameraIcon, UploadIcon } from './icons'
import { buttonPrimary, buttonSecondary } from './ui'

interface Props {
  maxUploadMb: number
  busy: boolean
  preview: { src: string; name: string } | null
  onFile: (file: File) => void
  onCamera: () => void
}

export function QrDropzone({ maxUploadMb, busy, preview, onFile, onCamera }: Props) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [dragging, setDragging] = useState(false)
  const dragDepth = useRef(0)

  const openPicker = () => inputRef.current?.click()

  const onDragEnter = (event: DragEvent) => {
    event.preventDefault()
    dragDepth.current += 1
    setDragging(true)
  }
  const onDragLeave = (event: DragEvent) => {
    event.preventDefault()
    dragDepth.current = Math.max(0, dragDepth.current - 1)
    if (dragDepth.current === 0) setDragging(false)
  }
  const onDrop = (event: DragEvent) => {
    event.preventDefault()
    dragDepth.current = 0
    setDragging(false)
    const file = event.dataTransfer.files?.[0]
    if (file) onFile(file)
  }

  return (
    <div
      data-testid="qr-dropzone"
      data-dragging={dragging}
      onDragEnter={onDragEnter}
      onDragOver={(event) => {
        event.preventDefault()
        event.dataTransfer.dropEffect = 'copy'
      }}
      onDragLeave={onDragLeave}
      onDrop={onDrop}
      className="relative rounded-[6px] border border-rule bg-surface transition-colors data-[dragging=true]:border-accent data-[dragging=true]:bg-accent-soft"
    >
      <FinderFrame active={dragging} />

      <div className="relative flex flex-col items-center px-14 py-16 text-center sm:px-20 sm:py-20">
        {preview ? (
          <figure className="mb-6 flex flex-col items-center gap-2">
            <img
              src={preview.src}
              alt="Yüklenen QR görseli"
              className="max-h-36 max-w-[12rem] rounded-[3px] border border-rule object-contain"
            />
            <figcaption className="max-w-[16rem] truncate text-sm text-ink-3" title={preview.name}>
              {preview.name}
            </figcaption>
          </figure>
        ) : null}

        <p className="text-xl font-semibold tracking-[-0.01em] text-ink">
          {dragging ? 'Bırakın, QR kod çözülsün' : preview ? 'Başka bir QR görseli bırakın' : 'QR görselini buraya bırakın'}
        </p>
        <p className="mt-2 max-w-[34ch] text-sm leading-relaxed text-ink-3">
          PNG, JPG veya WebP, en fazla {maxUploadMb.toLocaleString('tr-TR')} MB. Ekran görüntüsünü yapıştırmak için Ctrl+V da kullanabilirsiniz.
        </p>

        <div className="mt-7 flex flex-wrap justify-center gap-3">
          <button type="button" className={buttonPrimary} onClick={openPicker} disabled={busy}>
            <UploadIcon />
            Dosya seç
          </button>
          <button type="button" className={buttonSecondary} onClick={onCamera} disabled={busy}>
            <CameraIcon />
            Kamerayla tara
          </button>
        </div>
      </div>

      <input
        ref={inputRef}
        type="file"
        accept={ACCEPT_ATTRIBUTE}
        className="sr-only"
        tabIndex={-1}
        aria-label="QR görseli seç"
        data-testid="qr-file-input"
        onChange={(event) => {
          const file = event.target.files?.[0]
          event.target.value = ''
          if (file) onFile(file)
        }}
      />
    </div>
  )
}
