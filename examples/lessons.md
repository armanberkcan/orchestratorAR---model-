# lessons.md (mock örnek, developer)

Kural: yalnız kullanıcı feedback'i ve agent'ın kendi gözlemi. Format: `- (tarih) ne yap/yapma — neden (kaynak: feedback|gözlem)`
En fazla ~40 satır; dolunca ekleme, birleştir. Emin olunmayan satır `[?]` ile biter (haftalık kontrolde yalnız bunlar sorulur).
Aynı hata ikinci kez olduysa satır `[tekrar]` ile biter (kalıcı kural/hook adayı).

## Teknoloji varsayılanı
- (2026-01-05) mobilde Expo + TypeScript ile başla; native modül gerekirse bare workflow'u öner — kurulum hızlı (kaynak: feedback)

## Feedback
- (2026-01-12) tek ekranda en fazla bir ana eylem koy — kullanıcı sade arayüz istiyor (kaynak: feedback)
- (2026-01-20) teslim raporunu 120 kelimeyi geçirme — uzun rapor okunmuyor (kaynak: feedback)

## Gözlem
- (2026-01-18) tarihleri UTC sakla — saat dilimi farkı iki projede testte yakalandı (kaynak: gözlem) [tekrar]
- (2026-01-25) yolu verilmeyen dosyayı arama, raporda sor — daha ucuz çıktı (kaynak: gözlem)
- (2026-02-02) yavaş derlemede önce önbelleği temizle — süre yarıya indi, her projede geçerli mi bilinmiyor (kaynak: gözlem) [?]
