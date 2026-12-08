/**
 * QR kodun konum işaretleri (finder pattern) ve zamanlama deseni ile çizilmiş çerçeve.
 * Yükleme alanını gerçek bir QR kodun "sessiz bölgesi" gibi gösterir.
 * Gerçek QR'daki gibi üç köşede konum işareti, dördüncü köşede hizalama işareti vardır.
 */
const MODULE = 5 // px

function FinderPattern({ size = 7 }: { size?: number }) {
  return (
    <svg
      width={size * MODULE}
      height={size * MODULE}
      viewBox={`0 0 ${size} ${size}`}
      shapeRendering="crispEdges"
      aria-hidden="true"
      className="block"
    >
      <rect width={size} height={size} fill="currentColor" />
      <rect x="1" y="1" width={size - 2} height={size - 2} fill="var(--color-surface)" />
      <rect x="2" y="2" width={size - 4} height={size - 4} fill="currentColor" />
    </svg>
  )
}

export function FinderFrame({ active }: { active: boolean }) {
  const inset = 'var(--frame-inset)'
  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 text-accent [--frame-inset:14px] sm:[--frame-inset:18px]"
    >
      <div
        className="absolute transition-transform duration-200 ease-out"
        style={{ top: inset, left: inset, transform: active ? `translate(${MODULE}px, ${MODULE}px)` : undefined }}
      >
        <FinderPattern />
      </div>
      <div
        className="absolute transition-transform duration-200 ease-out"
        style={{ top: inset, right: inset, transform: active ? `translate(-${MODULE}px, ${MODULE}px)` : undefined }}
      >
        <FinderPattern />
      </div>
      <div
        className="absolute transition-transform duration-200 ease-out"
        style={{ bottom: inset, left: inset, transform: active ? `translate(${MODULE}px, -${MODULE}px)` : undefined }}
      >
        <FinderPattern />
      </div>
      <div
        className="absolute transition-transform duration-200 ease-out"
        style={{
          bottom: `calc(${inset} + ${MODULE * 2}px)`,
          right: `calc(${inset} + ${MODULE * 2}px)`,
          transform: active ? `translate(-${MODULE}px, -${MODULE}px)` : undefined,
        }}
      >
        <FinderPattern size={5} />
      </div>

      {/* Zamanlama desenleri: üst konum işaretlerinin alt satırı ve sol işaretlerin sağ sütunu hizasında */}
      <div
        className="absolute opacity-30"
        style={{
          top: `calc(${inset} + ${MODULE * 6}px)`,
          left: `calc(${inset} + ${MODULE * 8}px)`,
          right: `calc(${inset} + ${MODULE * 8}px)`,
          height: MODULE,
          backgroundImage: `repeating-linear-gradient(90deg, currentColor 0 ${MODULE}px, transparent ${MODULE}px ${MODULE * 2}px)`,
        }}
      />
      <div
        className="absolute opacity-30"
        style={{
          left: `calc(${inset} + ${MODULE * 6}px)`,
          top: `calc(${inset} + ${MODULE * 8}px)`,
          bottom: `calc(${inset} + ${MODULE * 8}px)`,
          width: MODULE,
          backgroundImage: `repeating-linear-gradient(180deg, currentColor 0 ${MODULE}px, transparent ${MODULE}px ${MODULE * 2}px)`,
        }}
      />
    </div>
  )
}

/** Logo için tek bir konum işareti */
export function FinderMark({ className = '' }: { className?: string }) {
  return (
    <svg viewBox="0 0 7 7" shapeRendering="crispEdges" aria-hidden="true" className={className}>
      <rect width="7" height="7" fill="currentColor" />
      <rect x="1" y="1" width="5" height="5" fill="var(--color-paper)" />
      <rect x="2" y="2" width="3" height="3" fill="currentColor" />
    </svg>
  )
}
