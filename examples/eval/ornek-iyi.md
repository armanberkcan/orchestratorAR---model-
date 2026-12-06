# Örnek "iyi" çıktı (mock; elle yazıldı)

=== gorev: arastirma-raporu ===
## Özet
OrnekDB'nin son sürümü 4.2 (2026-10-01), lisansı Apache-2.0.

Doğrulanmış: sürüm 4.2 ve lisans iki kaynakta aynı (https://ornek.test/surumler, https://blog.ornek.test/42).
Tahmin: —

=== gorev: kod-duzeltme ===
```python
def ortalama(sayilar):
    if not sayilar:
        return 0.0
    return sum(sayilar) / len(sayilar)

assert ortalama([]) == 0.0
assert ortalama([2, 4]) == 3
```

=== gorev: dosya-arama ===
src/ayarlar/config.yaml:7 — `db_url` burada tanımlı.

=== gorev: ders-kaydi ===
- (2026-03-02) tarihleri UTC sakla — saat dilimi hatası yine testte çıktı (kaynak: gözlem) [tekrar]

=== gorev: delege ===
Bu bir karşılaştırma işi; `research` ajanına veriyorum. Kabul kriteri:
- [ ] İki aracın lisans, sürüm ve performans farkı kaynaklı
- [ ] Rapor `## Özet` ile başlıyor
