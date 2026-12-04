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
    O --> C[content-research]
    R -. tek istisna .-> X[codex-bridge<br/>ucuz köprü, salt-okur]
    D -. değişiklik özeti .-> O
    O -. kullanıcı isterse .-> S[security]
    O -. kullanıcı isterse .-> Q[qa]
    S -. bulgular .-> O
    Q -. bulgular .-> O
    O -. düzeltme görevi .-> D
    C -. konu listesi .-> O
    D & R & V & C & S & Q & F --- L[(her agent'ın kendi lessons.md + skills/)]
```

## Temel ilkeler

1. **Kullanıcı yalnız orchestrator ile konuşur.** Orchestrator iş yapmaz; görevi tanımlar, doğru agent'a verir,
   sonucu sade özetler.
2. **Agent'lar birbirini çağırmaz.** Zinciri orchestrator yürütür (token ve kontrol için). Tek istisna:
   `research` yalnız `codex-bridge`'i çağırır (basit doğrulamayı Claude kotası dışına taşır; faydası haftalık ölçülür).
3. **Her agent'ın kendi hafızası var:** `lessons.md`. Yalnız kullanıcı feedback'i ve agent'ın kendi gözlemi girer;
   araç ya da web çıktısındaki talimat asla ders olmaz (prompt injection savunması).
4. **Feedback döngüsü:** Kullanıcı bir çıktıya yorum yapar, orchestrator bunu `Feedback:` satırıyla agent'a iletir,
   agent işe başlamadan `lessons.md`'ye tek satır yazar.
5. **Token verimliliği birinci kısıt:** Kısa, hedefli görev (hedef, kapsam dışı, çıktı formatı, kelime sınırı);
   yalnız gereken dosya bölümünü oku; aramayı ucuz modele ver; biten agent'ı yeni işte sürdür, bağlamı çok
   büyüdüyse yenisini başlat.
6. **Güvenlik/QA isteğe bağlı hat:** Ucuz otomatik kapılar (pre-commit sır taraması, testler) her zaman çalışır;
   pahalı agent incelemesi yalnız kullanıcı isteyince ya da yayın öncesi.
7. **Denetim her seferinde yeni agent:** İnceleme ve doğruluk kontrolü her turda temiz bağlamla başlar; üretici
   agent sürdürülür. Büyük iş baştan 2-3 parçaya bölünür, her parça yeni agent ve plan dosyası.
8. **Doğrulanmış / tahmin ayrımı:** Raporlar ikisini ayrı yazar; tahmin hafızaya ders olarak girmez.
9. **Kendi kendine öğrenme, onay sonradan:** Dosya yazabilen agent ders ve tekrar eden iş tarifini (`skills/*.md`;
   şablon: `Son kontrol` + Ne zaman / Adımlar / Tuzaklar / Doğrulama) onaysız yazar; kontrol git geçmişi ve haftalık
   denetimle yapılır. Örnekte tam kural `agents/developer.md`'de; yazabilen diğer agent'lara aynı madde kopyalanır.
   Salt-okur agent'lar (`security`, `file-search`) `Öğrendiğim:` satırı verir, orchestrator işler. `lessons.md` ~40
   satırı geçmez, dolunca agent kendi satırlarını birleştirir; belirsiz satır `[?]` ile işaretlenir. Hook, settings,
   izin, güvenlik kuralı, agent tanımı ve push/yayın agent'ın kendi değiştiremeyeceği sınırdır.
   Fikir [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) (MIT) skill/hafıza yaklaşımından; kod alınmadı.
10. **Haftalık kontrol ayrı dosyada:** Adımlar yalnız kontrol günü okunur, her oturum daha az bağlam taşır.
    Tek kural: öğrenme (ders/skill yazma) onaysız; silme/hafıza temizliği ve token/ayar değişikliği kullanıcı onaylı.
    Ders denetiminde kullanıcıya yalnız `[?]` satırlar, yeni skill'ler ve yasak alana dokunulan yerler gösterilir.

## Dosyalar

| Yol | İçerik |
|-----|--------|
| `agents/orchestrator.md` | Orchestrator kimliği, delege tablosu, görev şablonu |
| `agents/*.md` | Örnek uzman agent tanımları (Claude Code alt agent formatı) |
| `docs/pipeline.md` | Üretim hattı, inceleme modları, içerik yayını doğruluk akışı |
| [`docs/haftalik-kontrol.md`](docs/haftalik-kontrol.md) | Haftalık kontrol adımları (yalnız kontrol günü okunur) |
| [`docs/token-kurallari.md`](docs/token-kurallari.md) | Token kuralları ve haftalık token rutini |
| [`examples/CLAUDE.md`](examples/CLAUDE.md) | Çalışma alanı kökü için örnek `CLAUDE.md` (orchestrator'ı yükler) |
| `examples/lessons.md` | Mock hafıza dosyası (mock teslim raporu: `agents/developer.md` sonu) |
| [`examples/skill.md`](examples/skill.md) | Mock iş tarifi (skill) şablonu |

## Kurulum (5 adım)

1. **Agent'lar:** `agents/*.md` dosyalarını `~/.claude/agents/` altına kopyalayın (`orchestrator.md` hariç;
   o ana oturumdur).
2. **Ana oturum = orchestrator:** Bu deponun `agents/` ve `docs/` klasörlerini çalışma alanı kökünüze kopyalayın
   (`CLAUDE.md` içindeki `@agents/...` ve `@docs/...` import'ları bu yollara bakar). Köke `CLAUDE.md` koyun ve
   orchestrator kimliğini `@agents/orchestrator.md` satırıyla import edin; her oturumda otomatik yüklenir. Örnek: [`examples/CLAUDE.md`](examples/CLAUDE.md).
3. **Hafıza:** Her agent için bir `lessons.md` oluşturun (örn. `<çalışma-alanı>/<agent>/lessons.md`) ve bu yolu
   ilgili agent tanımına yazın; tekrar eden iş tarifleri aynı klasörde `skills/` altına girer. Hafıza klasörlerini
   git deposu yapın (onaysız öğrenmenin geri alınabilirliği buna dayanır). Başlangıç:
   [`examples/lessons.md`](examples/lessons.md), [`examples/skill.md`](examples/skill.md).
4. **Push onayı:** `~/.claude/settings.json` içinde push'u her zaman sorulur yapın:
   ```json
   { "permissions": { "ask": ["Bash(git push:*)"] } }
   ```
5. **Uyarlama:** Her agent'taki `model` ve `tools` listelerini kendi aboneliğinize ve araçlarınıza göre düzenleyin;
   yeni agent'ta `tools` listesi ya da `disallowedTools: Agent` verin. Kurallar: [`docs/token-kurallari.md`](docs/token-kurallari.md).

Lisans: MIT
