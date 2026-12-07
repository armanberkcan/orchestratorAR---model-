# Teslim öncesi doğrulama

Ajanın ürettiği raporu doğrudan hedef dosyanın üzerine yazmak yerine: önce aday dosyaya yaz, kontrol et, geçerse tek adımda değiştir. Geçmezse eski sürüm aynen kalır ve neden yazılır. Böylece yarım ya da kuralsız bir rapor iyi bir sürümün yerini almaz.

Örnek kontroller (araştırma raporu için):
- boş olmayan `## Özet` bölümü,
- en az bir `http(s)://` kaynak linki.

Kontrolden geçen aday aynı klasörde geçici dosyaya yazılır, diske işlenir (`fsync`) ve `os.replace` ile hedefin yerine konur; yazma yarıda kesilirse hedef değişmez, geçici dosya silinir. Hedef bir sembolik bağlantıysa önce gösterdiği gerçek dosya bulunur; bağlantı korunur, gerçek dosya güncellenir.

## Kullanım
```bash
python3 examples/teslim-dogrulama/teslim_kontrol.py aday.md reports/rapor.md
python3 examples/teslim-dogrulama/test_teslim_kontrol.py   # betiğin kendi testi
```

Örnek adaylar: [`aday-gecen.md`](aday-gecen.md) (teslim edilir), [`aday-kalan.md`](aday-kalan.md) (reddedilir: boş özet, link yok).

Çıkış kodu: 0 teslim edildi, 1 reddedildi (hedef değişmedi), 2 kullanım/yazma hatası. Kontroller yalnız biçime bakar, içeriğin doğruluğunu değil; kendi rapor türünüz için `kontrol()` işlevine kural ekleyin.
