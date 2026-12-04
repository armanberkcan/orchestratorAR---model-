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
| 8 | Öğrenme | Gerekirse `lessons.md`'ye tek satır | Aynı |

Kapı kırmızıyken iş bitmiş sayılmaz. En fazla 2 düzeltme turu; sonrası kullanıcı kararı.
Her inceleme turu yeni agent'la başlar (önceki bulgular dosyadan okunur). Çok adımlı iş 2-3 parçaya bölünür.

## İçerik yayını (X gönderisi vb.)
1. `content-research` taslağı yazar (kaynaklı, karakter sayısı betikle ölçülmüş).
2. **Doğruluk kontrolü:** Yeni bir `research` agent'ı taslağı kaynaklara ve gerçek yapıya karşı denetler, raporu
   dosyaya yazar: her madde Hazır / Düzelt.
3. Düzeltme taslak agent'ında yapılır; sonraki kontrol turu yine yeni agent'la, "Hazır" çıkana kadar.
4. Görsellerde dosya yolu, iç agent adı, kurum/kişi bilgisi yok; panolarda tahmin değil yalnız ölçülen sayı.
5. Yayın yalnız kullanıcı onayıyla; kontrolsüz yayın yok.

Token kuralları: [token-kurallari.md](token-kurallari.md).

## Haftalık bakım rutini
1. Her `lessons.md`'yi gözden geçir: tekrarlananları birleştir, eskimişleri çıkar, uzayanı sadeleştir.
2. Agent tanımlarını hafızayla karşılaştır; kalıcı hale gelen dersi talimata taşı.
3. Kapıları doğrula: pre-commit sır taraması ve testler her projede çalışıyor mu?
4. Bağımlılık denetimi; açıkları raporla, otomatik `--force` düzeltme yok.
5. Token rutini: [token-kurallari.md](token-kurallari.md) § 8.
