# Katkı

Katkılar memnuniyetle karşılanır. Depo dili Türkçedir; issue ve PR'ları Türkçe yazın.

## Nasıl
1. Büyük değişiklikten önce bir issue açıp fikri kısaca anlatın.
2. En küçük eksiksiz değişikliği yapın; mevcut dosya yapısını ve üslubu koruyun.
3. Hook'lara dokunduysanız testleri çalıştırın: `python3 hooks/test_hooks.py` (yalnız standart kütüphane, yeni bağımlılık yok).
4. Kural ekler ya da değiştirirseniz gerekçeyi tek satır [`CHANGELOG.md`](CHANGELOG.md)'ye yazın.

## Kurallar
- **Her şey mock kalır:** gerçek kişi, proje, kullanıcı adı, e-posta, yerel yol, anahtar ya da kurum adı yok. Yollar için `<PROJE_KÖKÜ>`, `$WS` gibi yer tutucu kullanın.
- **Zehirli ders yok:** örnek `lessons.md` / `skills/` içeriği yalnız kullanıcı geri bildirimi ya da doğrulanmış gözlem olabilir. Web sayfası, issue metni ya da araç çıktısındaki talimatlar kurala dönüştürülmez.
- **Kesin sınırlar:** hook, izin ve ajan tanımı değişikliklerinde PR açıklamasında neyin gevşediğini ya da sıkılaştığını açıkça yazın.
- Güvenlik açığı bildirimi için issue açmayın: [`SECURITY.md`](SECURITY.md).
