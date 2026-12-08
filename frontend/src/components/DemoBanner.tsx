/** Demo modunda her sayfanın üstünde görünen, kapatılamayan uyarı şeridi */
export function DemoBanner() {
  return (
    <div role="note" aria-label="Demo modu uyarısı" className="demo-hatch border-b border-caution-line">
      <p className="mx-auto w-full max-w-6xl px-4 py-2.5 text-sm text-ink sm:px-6 lg:px-8">
        <strong className="font-semibold text-caution">Demo modu.</strong>{' '}
        Analiz sonuçları bir makine öğrenmesi modelinden gelmiyor; arayüzü denemek için basit kurallarla üretiliyor.
        <span className="hidden sm:inline"> Gerçek modeli bağlamak için </span>
        <code className="hidden rounded-[2px] bg-surface/70 px-1 font-mono text-[13px] sm:inline">VITE_API_MODE=api</code>
        <span className="hidden sm:inline"> ayarını kullanın.</span>
      </p>
    </div>
  )
}
