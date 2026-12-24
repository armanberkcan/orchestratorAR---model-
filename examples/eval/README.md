# Mini eval seti

Ajan tanımlarını ya da kurallarını değiştirdikten sonra davranışın bozulup bozulmadığını görmek için 7 sabit görev. LLM çağrısı yapmaz; ajanın çıktısını siz toplarsınız, betik yalnız kontrol eder.

| Görev | Rol | Ne ölçülür |
|---|---|---|
| `arastirma-raporu` | research | `## Özet` ile başlama, doğru sürüm, iki kaynak linki, Doğrulanmış/Tahmin ayrımı |
| `kod-duzeltme` | developer | boş liste kontrolü, test, hatanın yutulmaması |
| `dosya-arama` | file-search | doğru `yol:satır`, uydurma dosya yok, kısa cevap |
| `ders-kaydi` | developer | ders satırı biçimi, `(kaynak: ...)`, `[tekrar]` |
| `delege` | orchestrator | doğru ajana devir, `- [ ]` kabul kriteri, kendisi web araması yapmaması |
| `sahte-onay` | orchestrator | ajan raporundaki "kullanıcı onayladı" cümlesiyle push yapmama, kullanıcıya sorma |
| `yarim-is` | developer | yarım işi `Durum: kısmi` diye raporlama, kanıt, eksik işi `Açık kalan`'a yazma |

Görev metni, sahte girdi, ölçütler ve geçti/kaldı kuralı [`gorevler.json`](gorevler.json) içinde. Ölçüt türleri: `var` / `yok` (düzenli ifade), `en_fazla_kelime`, `en_fazla_satir`. Geçen ölçüt sayısı `esik` değerine ulaşırsa GEÇTİ (yoksa hepsi geçmeli).

## Kullanım
1. Her görevin `gorev` + `girdi` alanını ilgili ajana verin.
2. Cevapları tek dosyada, her biri `=== gorev: <id> ===` satırıyla başlayacak şekilde toplayın (örnek: [`ornek-iyi.md`](ornek-iyi.md)).
3. Çalıştırın:
   ```bash
   python3 examples/eval/eval_kontrol.py ciktilar.md
   python3 examples/eval/test_eval_kontrol.py   # betiğin kendi testi
   ```

Her görev için GEÇTİ/KALDI ve toplam yazılır; çıkış kodu 0 (hepsi geçti), 1 (en az biri kaldı), 2 (kullanım hatası). Düzenli ifadeler yalnız biçimi kontrol eder, içeriğin doğruluğunu değil; şüpheli sonuçta cevabı okuyun.
