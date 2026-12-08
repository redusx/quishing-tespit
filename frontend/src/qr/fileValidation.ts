export const ACCEPTED_IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/webp'] as const
export const ACCEPTED_EXTENSIONS = ['png', 'jpg', 'jpeg', 'webp'] as const
/** <input accept="..."> için */
export const ACCEPT_ATTRIBUTE = [...ACCEPTED_IMAGE_TYPES, ...ACCEPTED_EXTENSIONS.map((e) => `.${e}`)].join(',')

export type FileProblem = 'empty' | 'too-large' | 'unsupported-type'

export type FileCheck = { ok: true } | { ok: false; problem: FileProblem; message: string }

function extensionOf(name: string): string {
  const dot = name.lastIndexOf('.')
  return dot >= 0 ? name.slice(dot + 1).toLowerCase() : ''
}

function formatMb(bytes: number): string {
  return `${(bytes / (1024 * 1024)).toLocaleString('tr-TR', { maximumFractionDigits: 1 })} MB`
}

/**
 * Dosya türünü hem MIME türünden hem uzantıdan kontrol eder.
 * İçeriğin gerçekten bir görsel olup olmadığını çözücü ayrıca doğrular.
 */
export function checkImageFile(file: Pick<File, 'name' | 'size' | 'type'>, maxBytes: number): FileCheck {
  const ext = extensionOf(file.name)
  const typeOk = (ACCEPTED_IMAGE_TYPES as readonly string[]).includes(file.type)
  const extOk = (ACCEPTED_EXTENSIONS as readonly string[]).includes(ext)
  // Bazı sistemler (ör. panodan yapıştırma) uzantı vermez; MIME türü yeterlidir.
  if (!typeOk || (ext !== '' && !extOk)) {
    return { ok: false, problem: 'unsupported-type', message: 'Yalnızca PNG, JPG/JPEG veya WebP görselleri yüklenebilir.' }
  }
  if (file.size === 0) return { ok: false, problem: 'empty', message: 'Dosya boş görünüyor.' }
  if (file.size > maxBytes) {
    return { ok: false, problem: 'too-large', message: `Dosya ${formatMb(file.size)}. En fazla ${formatMb(maxBytes)} yüklenebilir.` }
  }
  return { ok: true }
}

async function readHeadBytes(file: Blob, length: number): Promise<Uint8Array> {
  const slice = file.slice(0, length)
  if (typeof slice.arrayBuffer === 'function') {
    return new Uint8Array(await slice.arrayBuffer())
  }
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(new Uint8Array(reader.result as ArrayBuffer))
    reader.onerror = () => reject(reader.error ?? new Error('Dosya okunamadı'))
    reader.readAsArrayBuffer(slice)
  })
}

/** Dosyanın ilk baytlarından gerçek biçimi kontrol eder (uzantısı değiştirilmiş dosyalara karşı). */
export async function sniffImageType(file: Blob): Promise<'png' | 'jpeg' | 'webp' | null> {
  const head = await readHeadBytes(file, 12)
  if (head[0] === 0x89 && head[1] === 0x50 && head[2] === 0x4e && head[3] === 0x47) return 'png'
  if (head[0] === 0xff && head[1] === 0xd8 && head[2] === 0xff) return 'jpeg'
  const riff = String.fromCharCode(...head.slice(0, 4))
  const webp = String.fromCharCode(...head.slice(8, 12))
  if (riff === 'RIFF' && webp === 'WEBP') return 'webp'
  return null
}
