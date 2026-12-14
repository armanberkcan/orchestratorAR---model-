# Push öncesi tarama

Herkese açık depoya push etmeden önce kişisel bilgi ve sır arar: izlenen tüm dosyalar (çalışma ağacındaki hali) ve henüz push edilmemiş commit'lerin eklenen satırları, mesajları, yazar/committer e-postaları. Gitleaks gibi sır tarayıcılarının bakmadığı şeyleri hedefler: adınız, kullanıcı adınız, yerel yollar (`C:\Users\<ad>`, `/home/<ad>`), kişisel e-posta.

## Kullanım
```bash
cp examples/push-tarama/yasakli.ornek.txt examples/push-tarama/yasakli.txt   # doldurun; git'e girmez
python3 examples/push-tarama/push_tarama.py <depo-yolu>
python3 examples/push-tarama/test_push_tarama.py                              # betiğin kendi testi
```

Çıkış kodu: 0 `TEMİZ`, 1 bulgu (dosya:satır + maskelenmiş değer), 2 kullanım hatası. GitHub `noreply` ve `example.com` e-postaları ile yer tutucu yollar (`<ad>`, `%USERNAME%`, `user`) bulgu sayılmaz.

Akıştaki yeri: [`docs/pipeline.md`](../../docs/pipeline.md) yayın adımı. Önce bu tarama, sonra `security` incelemesi, sonra kullanıcı onayıyla push. Geçmişe girmiş bir bilgiyi silmek bu betiğin işi değil; bulgu commit'teyse geçmişi yeniden yazmak gerekir.
