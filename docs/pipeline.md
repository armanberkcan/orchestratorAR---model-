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
| 7 | Yayın | - | Önce TAM + kullanıcı onayı, sürüm etiketi |
| 8 | Öğrenme | Gerekirse `lessons.md`'ye tek satır | Aynı |

Kapı kırmızıyken iş bitmiş sayılmaz. En fazla 2 düzeltme turu; sonrası kullanıcı kararı.

## Token kuralları
- Yalnız gereken dosya/bölüm (grep, offset/limit); aynı dosyayı iki kez okuma.
- Log ve hata çıktısı en fazla ~20 satır.
- Arama ucuz modele, kod ve inceleme güçlü modele.
- Rapor kısa: önce sonuç, sonra risk.

## Haftalık bakım rutini
1. Her `lessons.md`'yi gözden geçir: tekrarlananları birleştir, eskimişleri çıkar, uzayanı sadeleştir.
2. Agent tanımlarını hafızayla karşılaştır; kalıcı hale gelen dersi talimata taşı.
3. Kapıları doğrula: pre-commit sır taraması ve testler her projede çalışıyor mu?
4. Bağımlılık denetimi; açıkları raporla, otomatik `--force` düzeltme yok.
5. Geçen haftanın token kullanımına bak; en pahalı 3 işi ve nedenini not et.
