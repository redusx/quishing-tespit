import type { SVGProps } from 'react'

type IconProps = SVGProps<SVGSVGElement>

const base = {
  width: 20,
  height: 20,
  viewBox: '0 0 20 20',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.75,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  'aria-hidden': true,
}

export function WarningIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <path d="M10 2.75 18 17H2L10 2.75Z" />
      <path d="M10 8v4" />
      <path d="M10 14.6v.1" />
    </svg>
  )
}

export function CheckIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <circle cx="10" cy="10" r="7.5" />
      <path d="m6.75 10.25 2.25 2.25 4.25-4.5" />
    </svg>
  )
}

export function QuestionIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <circle cx="10" cy="10" r="7.5" />
      <path d="M7.9 7.6a2.2 2.2 0 1 1 3.1 2c-.6.3-1 .8-1 1.5v.4" />
      <path d="M10 14.1v.1" />
    </svg>
  )
}

export function InfoIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <circle cx="10" cy="10" r="7.5" />
      <path d="M10 9v5" />
      <path d="M10 6.2v.1" />
    </svg>
  )
}

export function UploadIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <path d="M10 13V3.5" />
      <path d="m6.25 7 3.75-3.75L13.75 7" />
      <path d="M3.5 12.5v3.25c0 .4.35.75.75.75h11.5c.4 0 .75-.35.75-.75V12.5" />
    </svg>
  )
}

export function CameraIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <path d="M3 6.5c0-.55.45-1 1-1h2.2l1.3-2h5l1.3 2H16c.55 0 1 .45 1 1V15c0 .55-.45 1-1 1H4c-.55 0-1-.45-1-1V6.5Z" />
      <circle cx="10" cy="10.5" r="3" />
    </svg>
  )
}

export function CopyIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <rect x="6.5" y="6.5" width="10" height="10" rx="1.5" />
      <path d="M13.5 6.5V4.5c0-.55-.45-1-1-1h-8c-.55 0-1 .45-1 1v8c0 .55.45 1 1 1h2" />
    </svg>
  )
}

export function ResetIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <path d="M3.75 10a6.25 6.25 0 1 0 1.9-4.5" />
      <path d="M3.5 3v3.5H7" />
    </svg>
  )
}

/** Küçük ilerleme göstergesi: dönen kare (QR modülüne gönderme). Hareket azaltma tercihinde durur. */
export function Spinner({ className = '' }: { className?: string }) {
  return (
    <span
      aria-hidden="true"
      className={`inline-block size-3.5 animate-spin rounded-[2px] border-2 border-accent border-r-transparent ${className}`}
    />
  )
}
