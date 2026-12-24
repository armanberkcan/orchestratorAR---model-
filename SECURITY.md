# Güvenlik

## Bildirim
Açığı herkese açık issue olarak **yazmayın**. GitHub'da deponun **Security** sekmesinden **Report a vulnerability** (Private vulnerability reporting) ile özel bildirim açın. Etkilenen dosya, yeniden üretme adımları ve beklenen/gerçek davranışı ekleyin.

## Kapsam
- `hooks/` (denetim kaydı, oturum hatırlatıcı, attest, çağrı izni, PR takibi) atlatmaları. Bilinen sınırlar her dosyanın başında yazar; yenileri bildirin. Silme engeli ayrı depodadır: [agent-delete-sentry](https://github.com/armanberkcan/agent-delete-sentry).
- Ajan tanımlarında yetki yükseltme: bir ajanın `tools` listesi ya da talimatıyla izin tablosunun ([`docs/izinler.md`](docs/izinler.md)) dışına çıkabilmesi.
- **Dış talimat / zehirli ders:** web sayfası, dosya ya da araç çıktısındaki metnin `lessons.md`, `skills/` ya da kurallara sızabildiği bir yol.
- Örnek dosyalarda yanlışlıkla kalmış gizli bilgi ya da kişisel veri.

## Bilinçli onaysız yazım: `lessons.md` ve `skills/`
Örnek ayarlarda (`examples/settings.example.json`) `*/lessons.md` ve `*/skills/**` yazımı `allow` altındadır; ajanlar ders ve tarifi onay beklemeden yazar.
- **Risk:** web sayfası ya da araç çıktısındaki zehirli bir talimat ders dosyasına girip sonraki oturumları etkileyebilir.
- **Önlem:** bu dosyalar git ile izlenir ve haftalık kontrolde diff gözden geçirilir; ortak kurallar dış talimatın derse dönüşmesini yasaklar. Daha sıkı kontrol isteyen bu iki kuralı `ask` altına taşıyabilir.

## Not
Hook'lar referans sürümdür: hata durumunda engellemeden geçer (fail open; `call_guard.py` hariç, o reddeder) ve sandbox değildir. Gerçek koruma için Claude Code izin kuralları ([`examples/settings.example.json`](examples/settings.example.json)) ile birlikte kullanın.
