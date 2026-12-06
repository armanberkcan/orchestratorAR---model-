# Üretim hattı

Pahalı adım (agent incelemesi) en sonda ve yalnız ucuz kapılar geçince.

| # | Aşama | Küçük iş | Orta/büyük iş |
|---|-------|----------|---------------|
| 1 | İş tanımı + kabul kriteri | 1-2 madde | Madde listesi + kısa plan |
| 2 | Dal | `main`'e commit | Kısa ömürlü `feat/<ad>` dalı |
| 3 | Geliştirme + küçük test | Her adımda commit | Her adımda commit |
| 4 | Kapılar (0 token) | Stop hook + pre-commit sır taraması | Aynı + bağımlılık denetimi |
| 5 | İnceleme (yalnız kullanıcı isteyince) | HIZLI-BİRLEŞİK (tek `qa`) | TAM: `security` + `qa` paralel |
| 6 | Birleştirme | - | Kapılar ve inceleme geçince merge |
| 7 | Yayın | - | Önce TAM + kullanıcı onayı, sürüm etiketi + geri dönüş notu |
| 8 | Öğrenme (onaysız, sonradan kontrol) | Gerekirse `lessons.md`'ye tek satır | Aynı; tekrar eden işte `skills/` tarifi |

Kapı kırmızıyken iş bitmiş sayılmaz. En fazla 2 düzeltme turu; sonrası kullanıcı kararı.
Her inceleme turu yeni agent'la başlar (önceki bulgular dosyadan okunur). Çok adımlı iş 2-3 parçaya bölünür;
plan dosyasında her parçanın altında `- [ ]` kabul kriterleri olur, agent yalnız kutuyu işaretler, kriteri değiştirmez.

## İçerik yayını (X gönderisi vb.)
1. `content-research` taslağı yazar (kaynaklı, karakter sayısı betikle ölçülmüş).
2. **Doğruluk kontrolü:** `content-research` teslimden önce kendisi `research`'ü `[DENETİM]` etiketiyle çağırır; yeni
   `research` agent'ı taslağı kaynaklara karşı denetler, raporu `<ad>-denetim.md`'ye yazar: doğru / düzelt / çürük.
   Orchestrator aracı olmaz; maliyeti `hooks/audit_log.py` kaydeder.
3. Düzeltme taslak agent'ında yapılır; sonraki kontrol turu yine yeni `[DENETİM]` çağrısıyla (en fazla 2 tur).
4. Görsellerde dosya yolu, iç agent adı, kurum/kişi bilgisi yok; panolarda tahmin değil yalnız ölçülen sayı.
5. Yayın yalnız kullanıcı onayıyla; kontrolsüz yayın yok.
6. Yayın sonrası sayılar (24 s / 72 s) `research` tarafından tarayıcıda salt-okur alınır; kullanıcıya sorulmaz.

Token kuralları: [token-kurallari.md](token-kurallari.md).

## Haftalık bakım
Ayrı dosyada, yalnız kontrol günü okunur: [haftalik-kontrol.md](haftalik-kontrol.md).
