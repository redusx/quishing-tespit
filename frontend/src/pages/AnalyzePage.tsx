import { useCallback, useEffect, useRef, useState } from 'react'
import { toAnalysisResult, type Analyzer } from '../api/analyzer'
import type { AnalysisResult, InputOrigin } from '../api/types'
import type { AppConfig } from '../config'
import { CameraPanel } from '../components/CameraPanel'
import { QrDropzone } from '../components/QrDropzone'
import { UrlForm } from '../components/UrlForm'
import { ResultPanel } from '../components/result/ResultPanel'
import {
  EmptyResult,
  ErrorPanel,
  MultiQrPanel,
  NonUrlPanel,
  ProgressPanel,
  type ProgressStep,
  type UiError,
} from '../components/result/StatusPanels'
import { classifyQrContent, type QrContent } from '../lib/contentType'
import { NO_QR_ERROR, toUiError } from '../lib/errors'
import { checkUrl } from '../lib/urlInput'
import { decodeQrImage } from '../qr/decoder'
import { checkImageFile, sniffImageType } from '../qr/fileValidation'

type Phase =
  | { kind: 'idle' }
  | { kind: 'decoding' }
  | { kind: 'analyzing'; origin: InputOrigin; url: string }
  | { kind: 'choose'; items: QrContent[]; origin: InputOrigin }
  | { kind: 'non-url'; content: QrContent }
  | { kind: 'result'; result: AnalysisResult }
  | { kind: 'error'; error: UiError; retry?: () => void }

interface Props {
  analyzer: Analyzer
  config: AppConfig
  onResult: (result: AnalysisResult) => void
}

function progressSteps(phase: Phase): ProgressStep[] {
  const fromImage = phase.kind === 'decoding' || (phase.kind === 'analyzing' && phase.origin !== 'manual')
  const steps: ProgressStep[] = []
  if (fromImage) steps.push({ label: 'QR kod çözülüyor', state: phase.kind === 'decoding' ? 'active' : 'done' })
  steps.push({ label: 'Bağlantı doğrulanıyor', state: phase.kind === 'decoding' ? 'pending' : 'done' })
  steps.push({ label: 'Model sorgulanıyor', state: phase.kind === 'analyzing' ? 'active' : 'pending' })
  return steps
}

export function AnalyzePage({ analyzer, config, onResult }: Props) {
  const [phase, setPhase] = useState<Phase>({ kind: 'idle' })
  const [cameraOpen, setCameraOpen] = useState(false)
  const [preview, setPreview] = useState<{ src: string; name: string } | null>(null)
  const requestId = useRef(0)
  const abortRef = useRef<AbortController | null>(null)
  const headingRef = useRef<HTMLHeadingElement>(null)
  const resultAreaRef = useRef<HTMLDivElement>(null)

  const busy = phase.kind === 'decoding' || phase.kind === 'analyzing'

  // Önizleme adresini serbest bırak
  useEffect(() => () => {
    if (preview) URL.revokeObjectURL(preview.src)
  }, [preview])

  useEffect(() => () => abortRef.current?.abort(), [])

  // Sonuç geldiğinde odağı başlığa taşı; küçük ekranlarda sonuca kaydır.
  useEffect(() => {
    if (!['result', 'error', 'non-url', 'choose'].includes(phase.kind)) return
    headingRef.current?.focus({ preventScroll: true })
    const narrow = typeof window.matchMedia === 'function' && window.matchMedia('(max-width: 1023px)').matches
    if (narrow && typeof resultAreaRef.current?.scrollIntoView === 'function') {
      const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
      resultAreaRef.current.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' })
    }
  }, [phase])

  const analyzeUrl = useCallback(
    async (rawUrl: string, origin: InputOrigin) => {
      const check = checkUrl(rawUrl)
      if (!check.ok) {
        setPhase({ kind: 'error', error: { title: 'Geçersiz bağlantı', message: check.message, retryable: false } })
        return
      }
      abortRef.current?.abort()
      const controller = new AbortController()
      abortRef.current = controller
      const id = ++requestId.current
      setPhase({ kind: 'analyzing', origin, url: check.url })
      try {
        const response = await analyzer.analyze(check.url, controller.signal)
        if (id !== requestId.current) return
        const result = toAnalysisResult(response, { source: analyzer.source, origin, url: check.parts })
        setPhase({ kind: 'result', result })
        onResult(result)
      } catch (error) {
        if (id !== requestId.current || controller.signal.aborted) return
        setPhase({ kind: 'error', error: toUiError(error), retry: () => void analyzeUrl(rawUrl, origin) })
      }
    },
    [analyzer, onResult],
  )

  const handleQrContent = useCallback(
    (content: QrContent, origin: InputOrigin) => {
      if (content.type === 'url') void analyzeUrl(content.raw, origin)
      else setPhase({ kind: 'non-url', content })
    },
    [analyzeUrl],
  )

  const handleDecoded = useCallback(
    (texts: string[], origin: InputOrigin) => {
      if (texts.length === 0) {
        setPhase({ kind: 'error', error: NO_QR_ERROR })
        return
      }
      const items = texts.map(classifyQrContent)
      if (items.length > 1) setPhase({ kind: 'choose', items, origin })
      else handleQrContent(items[0], origin)
    },
    [handleQrContent],
  )

  const handleFile = useCallback(
    async (file: File) => {
      setCameraOpen(false)
      const check = checkImageFile(file, config.maxUploadBytes)
      if (!check.ok) {
        setPhase({ kind: 'error', error: { title: 'Bu dosya yüklenemez', message: check.message, retryable: false } })
        return
      }
      const realType = await sniffImageType(file)
      if (realType === null) {
        setPhase({
          kind: 'error',
          error: {
            title: 'Bu dosya bir görsel değil',
            message: 'Dosyanın içeriği PNG, JPG veya WebP biçiminde değil. Uzantısı değiştirilmiş olabilir.',
            retryable: false,
          },
        })
        return
      }
      setPreview({ src: URL.createObjectURL(file), name: file.name || 'Yapıştırılan görsel' })
      const id = ++requestId.current
      abortRef.current?.abort()
      setPhase({ kind: 'decoding' })
      try {
        const texts = await decodeQrImage(file)
        if (id !== requestId.current) return
        handleDecoded(texts, 'qr-image')
      } catch (error) {
        if (id !== requestId.current) return
        setPhase({ kind: 'error', error: toUiError(error) })
      }
    },
    [config.maxUploadBytes, handleDecoded],
  )

  // Panodan görsel yapıştırma (ör. e-postadaki QR'ın ekran görüntüsü)
  useEffect(() => {
    const onPaste = (event: ClipboardEvent) => {
      const item = Array.from(event.clipboardData?.items ?? []).find((i) => i.kind === 'file' && i.type.startsWith('image/'))
      const file = item?.getAsFile()
      if (!file) return
      event.preventDefault()
      const named = file.name ? file : new File([file], `yapistirilan.${file.type.split('/')[1] ?? 'png'}`, { type: file.type })
      void handleFile(named)
    }
    window.addEventListener('paste', onPaste)
    return () => window.removeEventListener('paste', onPaste)
  }, [handleFile])

  const reset = useCallback(() => {
    abortRef.current?.abort()
    requestId.current += 1
    setPhase({ kind: 'idle' })
    setPreview(null)
  }, [])

  const onCameraDetected = useCallback(
    (texts: string[]) => {
      setCameraOpen(false)
      setPreview(null)
      handleDecoded(texts, 'camera')
    },
    [handleDecoded],
  )

  return (
    <div className="grid gap-10 lg:grid-cols-12 lg:gap-12">
      <section className="lg:col-span-7" aria-labelledby="analyze-title">
        <h1 id="analyze-title" className="text-[2rem] font-bold leading-[1.08] tracking-[-0.025em] text-ink sm:text-display">
          Okutmadan önce kontrol edin
        </h1>
        <p className="mt-4 max-w-[54ch] text-[17px] leading-relaxed text-ink-2">
          QR kodun görselini bırakın ya da içindeki bağlantıyı yapıştırın. Bağlantı açılmaz; makine öğrenmesi modeli yalnızca
          adresin kendisine bakarak risk tahmini yapar.
        </p>

        <div className="mt-8">
          {cameraOpen ? (
            <CameraPanel onDetected={onCameraDetected} onClose={() => setCameraOpen(false)} />
          ) : (
            <QrDropzone
              maxUploadMb={config.maxUploadBytes / (1024 * 1024)}
              busy={busy}
              preview={preview}
              onFile={(file) => void handleFile(file)}
              onCamera={() => {
                reset()
                setCameraOpen(true)
              }}
            />
          )}
        </div>

        <div className="my-8 flex items-center gap-4 text-sm text-ink-3" aria-hidden="true">
          <span className="h-px flex-1 bg-rule" />
          veya
          <span className="h-px flex-1 bg-rule" />
        </div>

        <UrlForm
          busy={busy}
          onSubmit={(url) => {
            setPreview(null)
            void analyzeUrl(url, 'manual')
          }}
        />
      </section>

      <div ref={resultAreaRef} className="scroll-mt-6 lg:col-span-5">
        <div className="lg:sticky lg:top-6">
          {phase.kind === 'idle' ? <EmptyResult /> : null}
          {phase.kind === 'decoding' || phase.kind === 'analyzing' ? (
            <ProgressPanel steps={progressSteps(phase)} detail={phase.kind === 'analyzing' ? phase.url : undefined} />
          ) : null}
          {phase.kind === 'result' ? <ResultPanel ref={headingRef} result={phase.result} onReset={reset} /> : null}
          {phase.kind === 'error' ? <ErrorPanel ref={headingRef} error={phase.error} onRetry={phase.retry} onReset={reset} /> : null}
          {phase.kind === 'non-url' ? <NonUrlPanel ref={headingRef} content={phase.content} onReset={reset} /> : null}
          {phase.kind === 'choose' ? (
            <MultiQrPanel ref={headingRef} items={phase.items} onChoose={(item) => handleQrContent(item, phase.origin)} onReset={reset} />
          ) : null}
        </div>
      </div>
    </div>
  )
}
