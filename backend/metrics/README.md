# metrics/

Deney sonuçları `experiment_results.json` adıyla bu klasöre konur ve `GET /api/metrics` ile yayınlanır.
Dosya her istekte yeniden okunur; güncelledikten sonra sunucuyu yeniden başlatmak gerekmez.

`experiment_results.example.json` dosyası biçimi gösterir. İçindeki sayılar **sentetiktir** ve
`"is_demo": true` ile işaretlidir. Gerçek sonuçlarınızı yazarken `"is_demo": false` yapın.

Arayüz, raporlanan doğruluk, kesinlik, duyarlılık, F1 ve yanlış alarm oranını karmaşıklık matrisinden
yeniden hesaplayıp karşılaştırır. Uyuşmazlık varsa sayfada uyarı gösterir.

Biçimin tamamı: `docs/API_SOZLESMESI.md`
