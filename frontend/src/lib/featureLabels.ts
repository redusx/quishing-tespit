/**
 * Model özellik adlarının Türkçe karşılıkları.
 * Modelin döndürdüğü özellik adları burada yoksa adın kendisi gösterilir;
 * yeni özellik eklendiğinde buraya bir satır eklemek yeterlidir.
 */
export const FEATURE_LABELS: Record<string, string> = {
  url_length: 'URL uzunluğu',
  domain_length: 'Alan adı uzunluğu',
  domain_name_length: 'Alan adı uzunluğu',
  hostname_length: 'Sunucu adı uzunluğu',
  path_length: 'Yol uzunluğu',
  path_depth: 'Yol derinliği',
  query_length: 'Sorgu uzunluğu',
  query_param_count: 'Sorgu parametresi sayısı',
  tld_length: 'Uzantı (TLD) uzunluğu',
  subdomain_count: 'Alt alan adı sayısı',
  dot_count: 'Nokta sayısı',
  token_count: 'Token sayısı',
  hyphen_count: 'Tire sayısı',
  has_hyphen_in_domain: 'Alan adında tire (-)',
  digit_count: 'Rakam sayısı',
  number_of_digits: 'Rakam sayısı',
  digit_ratio: 'Rakam oranı',
  percentage_numeric_chars: 'Sayısal karakter oranı (%)',
  special_character_count: 'Özel karakter sayısı',
  has_ip_address: 'IP adresi içeriyor',
  has_https: 'HTTPS kullanıyor',
  has_at_symbol: '@ işareti içeriyor',
  has_punycode: 'Punycode (xn--) içeriyor',
  has_port: 'Port numarası içeriyor',
  is_shortener: 'Kısaltma servisi',
  suspicious_file_extension: 'Şüpheli dosya uzantısı',
  suspicious_keyword_count: 'Şüpheli kelime sayısı',
  brand_similarity: 'Marka adına benzerlik',
  tld_risk: 'Uzantı risk puanı',
  domain_entropy: 'Alan adı entropisi',
  url_entropy: 'URL entropisi',
  entropy: 'Entropi',
  domain_age_days: 'Alan adı yaşı (gün)',
  host_text: 'Sunucu adı (modele giden metin)',
  route_text: 'Yol ve sorgu (modele giden metin)',
  kanonik_sunucu: 'Sunucu adı (www. atılmış)',
  kanonik_yol: 'Yol',
  kanonik_sorgu: 'Sorgu (utm_* atılmış)',
  uyari: 'Uyarı',
}

export function featureLabel(name: string): string {
  return FEATURE_LABELS[name] ?? name
}
