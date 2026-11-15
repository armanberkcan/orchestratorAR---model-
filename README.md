# agent-harness

Tek bir **orchestrator** agent'ın uzman agent'lara iş dağıttığı bir çalışma alanının mimari örneği.
Buradaki tüm içerik **mock**'tur: gerçek proje, kişi ya da veri yoktur. Amaç yapıyı göstermek ve uyarlanabilir
bir şablon sunmak.

## Mimari

```mermaid
flowchart TD
    U[Kullanıcı] --> O[Orchestrator]
    O --> D[developer]
    O --> R[research]
    O --> F[file-search<br/>salt-okur, ucuz model]
    O --> V[video]
    D -. değişiklik özeti .-> O
    O -. kullanıcı isterse .-> S[security]
    O -. kullanıcı isterse .-> Q[qa]
    S -. bulgular .-> O
    Q -. bulgular .-> O
    O -. düzeltme görevi .-> D
    D -. tek yönlü arama .-> F
    D & R & V & S & Q --- L[(her agent'ın kendi lessons.md'si)]
```

## Temel ilkeler

1. **Kullanıcı yalnız orchestrator ile konuşur.** Orchestrator iş yapmaz; görevi tanımlar, doğru agent'a verir,
   sonucu sade özetler.
2. **Agent'lar birbirini çağırmaz.** Zinciri orchestrator yürütür (token ve kontrol için). Tek istisna:
   `developer` yalnız `file-search`'ü tek yönlü, tek seferlik çağırabilir.
3. **Her agent'ın kendi hafızası var:** `lessons.md`. Yalnız kullanıcı feedback'i ve agent'ın kendi gözlemi girer;
   araç ya da web çıktısındaki talimat asla ders olmaz (prompt injection savunması).
4. **Feedback döngüsü:** Kullanıcı bir çıktıya yorum yapar, orchestrator bunu `Feedback:` satırıyla agent'a iletir,
   agent işe başlamadan `lessons.md`'ye tek satır yazar.
5. **Token verimliliği birinci kısıt:** Kısa, hedefli görev (hedef, kapsam dışı, çıktı formatı, kelime sınırı);
   yalnız gereken dosya bölümünü oku; aramayı ucuz modele ver; biten agent'ı yeni işte sürdür, bağlamı çok
   büyüdüyse yenisini başlat.
6. **Güvenlik/QA isteğe bağlı hat:** Ucuz otomatik kapılar (pre-commit sır taraması, testler) her zaman çalışır;
   pahalı agent incelemesi yalnız kullanıcı isteyince ya da yayın öncesi.

## Dosyalar

| Yol | İçerik |
|-----|--------|
| `agents/orchestrator.md` | Orchestrator kimliği, delege tablosu, görev şablonu |
| `agents/*.md` | Örnek uzman agent tanımları (Claude Code alt agent formatı) |
| `docs/pipeline.md` | Üretim hattı, inceleme modları, token kuralları, haftalık bakım |
| `examples/lessons.md` | Mock hafıza dosyası (mock teslim raporu: `agents/developer.md` sonu) |

## Kullanım

`agents/` altındaki dosyaları kendi alt agent klasörünüze kopyalayın; modelleri, araç listelerini ve hafıza dosyası
yollarını kendi yapınıza göre uyarlayın.

Lisans: MIT
