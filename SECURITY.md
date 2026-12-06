# Güvenlik

## Bildirim
Açığı herkese açık issue olarak **yazmayın**. GitHub'da deponun **Security** sekmesinden **Report a vulnerability** (Private vulnerability reporting) ile özel bildirim açın. Etkilenen dosya, yeniden üretme adımları ve beklenen/gerçek davranışı ekleyin.

## Kapsam
- `hooks/` (silme engeli, denetim kaydı, oturum hatırlatıcı) atlatmaları. Bilinen atlatmalar README'de ve `hooks/block_delete.py` başında listelidir; yenileri bildirin.
- Ajan tanımlarında yetki yükseltme: bir ajanın `tools` listesi ya da talimatıyla izin tablosunun ([`docs/izinler.md`](docs/izinler.md)) dışına çıkabilmesi.
- **Dış talimat / zehirli ders:** web sayfası, dosya ya da araç çıktısındaki metnin `lessons.md`, `skills/` ya da kurallara sızabildiği bir yol.
- Örnek dosyalarda yanlışlıkla kalmış gizli bilgi ya da kişisel veri.

## Not
Hook'lar referans sürümdür: hata durumunda engellemeden geçer (fail open) ve sandbox değildir. Gerçek koruma için Claude Code izin kuralları ([`examples/settings.example.json`](examples/settings.example.json)) ile birlikte kullanın.
