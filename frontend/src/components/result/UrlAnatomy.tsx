import type { UrlParts } from '../../lib/urlInput'

/**
 * Bağlantıyı parçalarına ayırarak gösterir. Bağlantının gerçekte ait olduğu
 * kayıtlı alan adı vurgulanır (tarayıcıların adres çubuğundaki gibi).
 * Bağlantı hiçbir zaman tıklanabilir değildir; yalnızca metin olarak gösterilir.
 */
export function UrlAnatomy({ url }: { url: UrlParts }) {
  const subdomain = url.subdomain ? `${url.subdomain}.` : ''
  const suffixAfterDomain = url.isIp ? '' : url.hostname.slice(subdomain.length + url.registrableDomain.length)
  return (
    <div>
      <p className="url-text max-h-40 overflow-y-auto text-[15px] leading-relaxed" data-testid="analyzed-url">
        <span className="text-ink-3">{url.protocol}://</span>
        {subdomain ? <span className="text-ink-2">{subdomain}</span> : null}
        <span className="font-semibold text-ink underline decoration-accent decoration-2 underline-offset-4">
          {url.registrableDomain}
        </span>
        {suffixAfterDomain ? <span className="text-ink-2">{suffixAfterDomain}</span> : null}
        {url.port ? <span className="text-ink-3">:{url.port}</span> : null}
        {url.rest ? <span className="text-ink-3">{url.rest}</span> : null}
      </p>

      <dl className="mt-4 grid grid-cols-[auto_1fr] gap-x-6 gap-y-1.5 text-sm">
        <dt className="text-ink-3">Alan adı</dt>
        <dd className="url-text text-ink" data-testid="registrable-domain">
          {url.registrableDomain}
        </dd>
        {url.hostname !== url.registrableDomain ? (
          <>
            <dt className="text-ink-3">Sunucu adı</dt>
            <dd className="url-text text-ink-2">{url.hostname}</dd>
          </>
        ) : null}
        <dt className="text-ink-3">Protokol</dt>
        <dd className="text-ink-2">{url.protocol === 'https' ? 'HTTPS' : 'HTTP (şifresiz bağlantı)'}</dd>
      </dl>

      {url.hasPunycode ? (
        <p className="mt-3 text-sm text-ink-2">
          Alan adı punycode (<span className="font-mono">xn--</span>) biçiminde. Latin dışı harfler içeriyor olabilir; benzer görünen
          harflerle başka bir siteyi taklit edebilir.
        </p>
      ) : null}
      <p className="mt-3 text-xs text-ink-3">
        Altı çizili kısım bağlantının gerçekte ait olduğu alan adıdır. Bu bileşenler tarayıcıda ayrıştırıldı; model çıktısı değildir.
      </p>
    </div>
  )
}
