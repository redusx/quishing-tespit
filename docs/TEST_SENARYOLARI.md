# Test senaryoları

## Otomatik testler

| Komut | Ne çalışır |
|---|---|
| `cd frontend && npm test` | Birim ve bileşen testleri (Vitest, jsdom). QR çözücü testleri gerçek ZXing motoruyla Node'da çalışır. |
| `cd frontend && npm run test:e2e` | Uçtan uca testler (Playwright): gerçek tarayıcıda masaüstü ve mobil (Pixel 7) görünümde, demo modunda |
| `cd backend && pytest` | Sunucu testleri: URL doğrulama, model yükleyici (gerçek scikit-learn nesnesiyle), deney sonuçları, HTTP uç noktaları |

### İstenen 10 senaryonun karşılığı

| # | Senaryo | Otomatik test |
|---|---|---|
| 1 | Geçerli QR kod görseli yüklenmesi | `src/qr/decoder.test.ts` ("geçerli bir QR görselini çözer"), `e2e/analyze.spec.ts` ("QR görselini tarayıcıda çözer…") |
| 2 | QR koddan URL çözümlenmesi | `src/qr/decoder.test.ts`, `src/lib/contentType.test.ts`, e2e'de çözülen URL ve alan adının ekranda doğrulanması |
| 3 | Bozuk veya okunamayan QR görseli | `src/qr/decoder.test.ts` (boş görsel, yarısı kesik PNG, görsel olmayan veri), e2e ("QR içermeyen görselde…", "uzantısı değiştirilmiş dosya", "desteklenmeyen dosya türü"), `src/qr/fileValidation.test.ts` |
| 4 | Geçersiz URL girilmesi | `src/lib/urlInput.test.ts` (12 geçersiz örnek), `src/pages/AnalyzePage.test.tsx`, e2e, `backend/tests/test_url_validation.py`, `backend/tests/test_api.py` (422) |
| 5 | API üzerinden başarılı analiz | `src/api/apiAnalyzer.test.ts`, `src/pages/AnalyzePage.test.tsx` ("API modunda backend yanıtını gösterir"), `backend/tests/test_api.py`, `backend/tests/test_predictor.py` |
| 6 | Backend bağlantısının başarısız olması | `src/api/apiAnalyzer.test.ts` (bağlantı hatası, zaman aşımı, 503), `src/pages/AnalyzePage.test.tsx` ("backend kapalıysa…", "model yüklenmemişse…") |
| 7 | Backend'in beklenmeyen yanıt döndürmesi | `src/api/apiAnalyzer.test.ts` (eksik alan, bilinmeyen sınıf, aralık dışı olasılık, yanlış tür, JSON olmayan yanıt, 500), `src/pages/AnalyzePage.test.tsx` |
| 8 | Zararlı ve normal sonuçların doğru görselleştirilmesi | `src/components/result/ResultPanel.test.tsx` (üç karar, renk, olasılık, XSS, bağlantının tıklanamaması), e2e |
| 9 | Demo ve gerçek model modlarının ayrılması | `src/api/analyzer.test.ts`, `src/components/result/ResultPanel.test.tsx`, `src/pages/AnalyzePage.test.tsx`, `src/history/historyStore.test.ts`, `src/metrics/metrics.test.tsx` |
| 10 | Mobil ekranlarda düzgün görüntüleme | `e2e/analyze.spec.ts` "duyarlı yerleşim" (üç sayfada yatay taşma yok, mobilde sonuç yükleme alanının altında) |

## Manuel test senaryoları

Sunum öncesinde veya kullanıcı denemelerinden önce elle kontrol edin. Test QR'larını oluşturmak için herhangi bir QR üreteci
kullanabilirsiniz; **gerçek zararlı bağlantılar kullanmayın**, aşağıdaki gibi uydurma adresler yeterlidir. M1 ve M2 hem demo
modunda hem çalışan V15 modeliyle aynı sonucu verir; mod belirtilen satırları o modda deneyin.

| # | Adımlar | Beklenen sonuç | Sonuç |
|---|---|---|---|
| M1 | `https://ornek.com.tr/menu` içeren QR görselini sürükleyip bırakın | Sonuç paneli yeşil, "Normal görünüyor"; URL ve alan adı (`ornek.com.tr`) doğru | ☐ |
| M2 | `https://giris.ornekbank-dogrula.xyz/hesap` içeren QR'ı "Dosya seç" ile yükleyin | Kırmızı "Zararlı olabilir"; altı çizili alan adı `ornekbank-dogrula.xyz` | ☐ |
| M3 | Aynı QR'ın ekran görüntüsünü alıp sayfada Ctrl+V (Mac'te Cmd+V) yapın | Görsel yüklenmiş gibi çözülür ve analiz edilir | ☐ |
| M4 | Telefonla sayfayı açın, "Kamerayla tara"ya basın ve ekrandaki bir QR'ı gösterin | İzin istenir; QR bulununca tarama durur ve sonuç gelir | ☐ |
| M5 | Kamera iznini reddedin | "Kamera kullanılamıyor" ve dosya yükleme önerisi | ☐ |
| M6 | QR olmayan bir fotoğraf yükleyin | "Görselde QR kod bulunamadı" ve ne yapılacağına dair ipucu | ☐ |
| M7 | Bulanık veya eğik çekilmiş bir QR fotoğrafı yükleyin | Okunursa sonuç, okunamazsa M6'daki mesaj (uygulama donmaz) | ☐ |
| M8 | Wi-Fi bilgisi içeren bir QR yükleyin | "Bu QR kod bir web bağlantısı içermiyor"; parola maskeli | ☐ |
| M9 | İki farklı QR içeren tek bir görsel yükleyin | "Görselde 2 QR kod bulundu" listesi; her biri ayrı analiz edilebilir | ☐ |
| M10 | 6 MB'lık bir PNG veya bir GIF yükleyin | "Bu dosya yüklenemez" ve nedeni | ☐ |
| M11 | URL kutusuna `javascript:alert(1)` yazıp "Analiz et"e basın | Form altında kırmızı hata; istek gönderilmez | ☐ |
| M12 | URL kutusuna `bit.ly/abc` yazın (demo modu) | Kehribar "Şüpheli" sonucu (API modunda V15 bu adrese "Zararlı olabilir" der) | ☐ |
| M13 | API modunda backend kapalıyken analiz yapın | Üst çubukta "Model API'sine ulaşılamıyor"; analizde "Model sunucusuna ulaşılamadı" ve "Tekrar dene" | ☐ |
| M14 | API modunda `models/` klasörü boşken analiz yapın | "Model henüz yüklenmedi" ve gerekli dosyalar | ☐ |
| M15 | Demo modunda her ekrana bakın | Üstte taramalı "Demo modu" şeridi; her sonuçta "Demo sonucu" etiketi; Model performansı sayfasında "Sentetik demo verisi" uyarısı | ☐ |
| M16 | Tarayıcının geliştirici araçlarında Ağ sekmesini açıp bir analiz yapın | QR'daki adrese hiçbir istek gitmez; görsel hiçbir yere yüklenmez | ☐ |
| M17 | Geçmiş sayfasına gidin, bir kayda tıklayın, sonra "Geçmişi temizle"ye iki kez basın | Kayıt ayrıntısı açılır; temizleme iki adımda onaylanır | ☐ |
| M18 | Demo modunda Model performansı sayfasında "Sonuç dosyası yükle" ile `backend/metrics/experiment_results.example.json` dosyasını açın | Demo uyarısıyla birlikte özet, karşılaştırma ve matris; "Yüklenen dosya: …" yazısı | ☐ |
| M19 | Telefonda (veya tarayıcının 375 px mobil görünümünde) üç sayfayı gezin | Yatay kaydırma yok; menü ve butonlar parmakla rahat dokunulabilir | ☐ |
| M20 | Yalnızca klavyeyle (Tab, Enter) bir analiz yapın | Odak her zaman görünür; sonuç geldiğinde odak sonuç başlığına geçer | ☐ |
