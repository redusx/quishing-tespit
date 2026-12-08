import { ApiError } from '../api/types'
import { QrDecodeError } from '../qr/decoder'
import type { UiError } from '../components/result/StatusPanels'

/** Her hata türünü, kullanıcıya ne olduğunu ve ne yapabileceğini söyleyen bir mesaja çevirir. */
export function toUiError(error: unknown): UiError {
  if (error instanceof ApiError) {
    switch (error.kind) {
      case 'network':
        return {
          title: 'Model sunucusuna ulaşılamadı',
          message: error.message,
          hint: 'Backend klasöründe "uvicorn app.main:app --reload --port 8000" komutuyla sunucuyu başlatın ve .env dosyasındaki VITE_API_BASE_URL değerini kontrol edin.',
          retryable: true,
        }
      case 'timeout':
        return { title: 'Sunucu zamanında yanıt vermedi', message: error.message, retryable: true }
      case 'model-unavailable':
        return {
          title: 'Model henüz yüklenmedi',
          message: error.message,
          hint: 'Backend, models/ klasöründe model.joblib ve model_meta.json dosyalarını bekliyor. Ayrıntılar README dosyasında.',
          retryable: true,
        }
      case 'bad-request':
        return { title: 'Sunucu bu bağlantıyı kabul etmedi', message: error.message, retryable: false }
      case 'invalid-response':
        return {
          title: 'Sunucudan beklenmeyen yanıt geldi',
          message: error.message,
          hint: 'Backend yanıtı docs/API_SOZLESMESI.md dosyasındaki yapıyla uyuşmuyor. Bu yanıt güvenilir olmadığı için sonuç gösterilmedi.',
          retryable: false,
        }
      case 'server':
        return { title: 'Sunucuda bir hata oluştu', message: error.message, retryable: true }
      case 'aborted':
        return { title: 'Analiz iptal edildi', message: error.message, retryable: true }
    }
  }
  if (error instanceof QrDecodeError) {
    return { title: 'Görsel okunamadı', message: error.message, retryable: false }
  }
  return {
    title: 'Beklenmeyen bir hata oluştu',
    message: error instanceof Error ? error.message : String(error),
    retryable: true,
  }
}

export const NO_QR_ERROR: UiError = {
  title: 'Görselde QR kod bulunamadı',
  message: 'Görsel açıldı ancak okunabilir bir QR kod tespit edilmedi.',
  hint: 'QR kodun tamamının göründüğü, net ve yeterince büyük bir görsel deneyin. Kod çok küçükse görüntüyü kırpıp yakınlaştırmak işe yarar.',
  retryable: false,
}
