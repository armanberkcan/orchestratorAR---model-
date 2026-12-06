# skills/sir-taramasi-kurulumu.md (mock örnek, developer)

Son kontrol: 2026-02-10
<!-- 60 günü geçerse haftalık kontrolde işaretlenir; agent sonraki kullanımda adımları doğrulayıp tarihi günceller. -->

## Ne zaman
Yeni projede ya da kapısı eksik eski projede ilk commit'ten önce.

## Adımlar
1. `.gitignore`'a `.env`, anahtar dosyaları, bağımlılık klasörünü ekle.
2. Pre-commit sır taramasını kur; boş commit ile kancanın çalıştığını gör.
3. Sahte bir test anahtarı içeren geçici dosyayı commit'lemeyi dene; engellenmeli. Sonra dosyayı geri al.

## Tuzaklar
- Kanca yalnız yerel depoda çalışır; klonlayan kişi kurulumu tekrar yapmalı (README'ye not düş).
- Örnek anahtarlar için tarama istisnası satır bazında verilir, dosya bazında değil.

## Doğrulama
Sahte anahtarlı commit reddedildi, temiz commit geçti.
