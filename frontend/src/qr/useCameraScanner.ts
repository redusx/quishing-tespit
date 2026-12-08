import { useCallback, useEffect, useRef, useState } from 'react'
import { decodeQrImage } from './decoder'

export type CameraStatus = 'idle' | 'starting' | 'scanning' | 'denied' | 'unavailable' | 'error'

const SCAN_INTERVAL_MS = 300
const MAX_FRAME_EDGE = 960

/**
 * Kameradan kare yakalayıp tarayıcıda QR arar. Görüntü hiçbir yere gönderilmez.
 * Kamera yalnızca güvenli bağlamda (https veya localhost) çalışır.
 */
export function useCameraScanner(onDetected: (texts: string[]) => void) {
  const videoRef = useRef<HTMLVideoElement | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const timerRef = useRef<number | null>(null)
  const canvasRef = useRef<HTMLCanvasElement | null>(null)
  const busyRef = useRef(false)
  // Her start/stop çağrısı yeni bir oturum açar; geç kalan getUserMedia yanıtları böylece kapatılır.
  const sessionRef = useRef(0)
  const onDetectedRef = useRef(onDetected)
  const [status, setStatus] = useState<CameraStatus>('idle')
  const [message, setMessage] = useState<string | null>(null)

  useEffect(() => {
    onDetectedRef.current = onDetected
  }, [onDetected])

  const stop = useCallback(() => {
    sessionRef.current += 1
    if (timerRef.current !== null) window.clearTimeout(timerRef.current)
    timerRef.current = null
    streamRef.current?.getTracks().forEach((track) => track.stop())
    streamRef.current = null
    if (videoRef.current) videoRef.current.srcObject = null
    setStatus((current) => (current === 'scanning' || current === 'starting' ? 'idle' : current))
  }, [])

  const scanFrame = useCallback(async () => {
    const video = videoRef.current
    if (!video || !streamRef.current) return
    if (!busyRef.current && video.readyState >= video.HAVE_CURRENT_DATA && video.videoWidth > 0) {
      busyRef.current = true
      try {
        const scale = Math.min(1, MAX_FRAME_EDGE / Math.max(video.videoWidth, video.videoHeight))
        const width = Math.round(video.videoWidth * scale)
        const height = Math.round(video.videoHeight * scale)
        const canvas = canvasRef.current ?? document.createElement('canvas')
        canvasRef.current = canvas
        canvas.width = width
        canvas.height = height
        const context = canvas.getContext('2d', { willReadFrequently: true })
        if (context) {
          context.drawImage(video, 0, 0, width, height)
          const texts = await decodeQrImage(context.getImageData(0, 0, width, height))
          if (texts.length > 0) {
            stop()
            onDetectedRef.current(texts)
            return
          }
        }
      } catch {
        // Tek bir karenin okunamaması normaldir; taramaya devam edilir.
      } finally {
        busyRef.current = false
      }
    }
    if (streamRef.current) timerRef.current = window.setTimeout(scanFrame, SCAN_INTERVAL_MS)
  }, [stop])

  const start = useCallback(async () => {
    setMessage(null)
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
      setStatus('unavailable')
      setMessage('Kamera bu sayfada kullanılamıyor. Kamera yalnızca https:// veya localhost üzerinden açılan sayfalarda çalışır.')
      return
    }
    sessionRef.current += 1
    const session = sessionRef.current
    setStatus('starting')
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: false,
      })
      if (session !== sessionRef.current) {
        // Bu sırada tarama durduruldu veya yeniden başlatıldı.
        stream.getTracks().forEach((track) => track.stop())
        return
      }
      streamRef.current = stream
      const video = videoRef.current
      if (!video) {
        stop()
        return
      }
      video.srcObject = stream
      video.setAttribute('playsinline', 'true')
      video.muted = true
      await video.play()
      if (session !== sessionRef.current) return
      setStatus('scanning')
      timerRef.current = window.setTimeout(scanFrame, SCAN_INTERVAL_MS)
    } catch (error) {
      if (session !== sessionRef.current) return
      stop()
      const name = error instanceof DOMException ? error.name : ''
      if (name === 'NotAllowedError' || name === 'SecurityError') {
        setStatus('denied')
        setMessage('Kamera izni verilmedi. Tarayıcının adres çubuğundan kamera iznini açabilir veya görseli dosya olarak yükleyebilirsiniz.')
      } else if (name === 'NotFoundError' || name === 'OverconstrainedError') {
        setStatus('unavailable')
        setMessage('Bu cihazda kullanılabilir bir kamera bulunamadı.')
      } else {
        setStatus('error')
        setMessage('Kamera başlatılamadı. Başka bir uygulama kamerayı kullanıyor olabilir.')
      }
    }
  }, [scanFrame, stop])

  useEffect(() => stop, [stop])

  return { videoRef, status, message, start, stop }
}
