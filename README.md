# orchestratorAR---model-

**Ne:** Tek bir orkestratörün arkasında küçük bir Claude Code alt ajan ekibi çalıştırmak için kopyalayıp uyarlayabileceğiniz bir şablon; hafıza, koruma hook'ları ve token bütçesi hazır gelir.  
**Kime:** Claude Code'u günlük kullanan, birden çok işi (kod, araştırma, içerik) tek oturumdan yönetmek isteyen geliştiriciler ve küçük ekipler.  
**Farkı:** Kurallar yalnız metinde kalmaz; ajan başına açık araç listeleri, izin kuralları ve hook'larla uygulanır, ajanlar onaysız öğrenir ama her şey git'ten haftalık denetlenir.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/armanberkcan/orchestratorAR---model-)](https://github.com/armanberkcan/orchestratorAR---model-/releases)
![Claude Code](https://img.shields.io/badge/Claude%20Code-sub--agents-8A63D2)
![Hooks: Python stdlib](https://img.shields.io/badge/hooks-python%20stdlib-3776AB)
![Status: mock template](https://img.shields.io/badge/content-mock-lightgrey)

> Buradaki her şey **mock**: gerçek proje, kişi ya da veri yok. Asıl amaç yapıyı göstermek.
> Ajan tanımları ve dokümanlar da Türkçe.

## Mimari

```mermaid
flowchart TD
    U[Kullanıcı] --> O[Orkestratör<br/>ana oturum]
    O --> D[developer]
    O --> R[research]
    O --> F[file-search<br/>salt okunur, ucuz model]
    O --> V[video]
    O --> C[content-research]
    R -. basit doğrulamalar .-> X[codex-bridge<br/>salt okunur, ayrı kota]
    C -.->|"[DENETİM] doğruluk kontrolü"| R
    D -. değişiklik özeti .-> O
    O -. istek üzerine .-> S[security]
    O -. istek üzerine .-> Q[qa]
    S & Q -. bulgular .-> O
    O -. düzeltme görevi .-> D
    H{{hook'lar: denetim maliyeti kaydı,<br/>oturum hatırlatıcı, attest, çağrı izni, PR takibi}} -.-> O
    I[(codex gelen kutusu)] -.-> O
    D & R & V & C & S & Q & F --- L[(ajan başına lessons.md + skills/<br/>ortak kurallar: ortak-kurallar.md)]
```

## Neden

- **Tek kapı, çok uzman.** Yalnızca tek bir orkestratörle konuşursunuz; o doğru ajana görevi kısaca tarif eder ve sonucu özetler. Ölçülü iki istisna dışında ajanlar birbirini çağırmaz.
- **İlk kısıt token.** Kısa görev tarifleri, arama için salt okunur ucuz modeller, her denetimde temiz bağlam ve token'ların nereye gittiğini ölçen haftalık bir rutin.
- **Ajanlar öğrenir, siz sonra denetlersiniz.** Her ajan kendi `lessons.md` dosyasını ve `skills/` tariflerini tutar, bunları onay beklemeden yazar; siz de git diff'ini haftada bir gözden geçirirsiniz. Web sayfalarında ya da araç çıktısında bulunan talimatlar asla derse dönüşmez.
- **Kurallar yalnız metinle değil, kodla uygulanır.** Hook'lar denetim maliyetini otomatik kaydeder, git'le uyuşmayan ajan raporunu geri çevirir ve haftalık kontrol zamanı geldiğinde hatırlatır.

## İlkeler

| # | İlke | Tek satırda |
|---|------|-------------|
| 1 | Tek giriş noktası | Sizinle yalnız orkestratör konuşur; işi devreder, kendisi yapmaz. |
| 2 | Ajandan ajana çağrı yok | İki istisna: `research` → `codex-bridge`, `content-research` → `research` (yalnız `[DENETİM]` kontrolleri). `hooks/call_guard.py` listede olmayan çağrıyı reddeder. |
| 3 | Her turda temiz denetçi | Güvenlik, QA ve doğruluk kontrolleri temiz bağlamla başlar; maliyetlerini bir hook kaydeder. |
| 4 | Kendi kendine öğrenme, sonradan denetim | Dersler ve skill tarifleri onaysız yazılır; git üzerinden haftalık gözden geçirilir. |
| 5 | Zehirli ders yok | Yalnız kullanıcı geri bildirimi ve doğrulanmış gözlemler; dış talimatlar raporlanır, asla uygulanmaz. |
| 6 | Kesin sınırlar | Hook'lar, ayarlar, izinler, güvenlik kuralları, ajan tanımları ve push/yayın yalnız kullanıcı onayıyla değişir; orkestratörün başında oturum özetlense de geçerli bir "Değişmez sınırlar" bloğu durur. |
| 7 | Tek kaynak + changelog | Ortak kurallar tek dosyada durur; tarih ve gerekçeler her oturumda yüklenmeyen bir changelog'a yazılır. |
| 8 | Önce ucuz kapılar | Gizli bilgi taraması ve testler her zaman çalışır; pahalı ajan denetimleri yalnız istek üzerine ya da yayın öncesinde. |
| 9 | Haftalık kontrol Pazartesi | Bir oturum hook'u hatırlatır; `/haftalik` kontrol listesini çalıştırır. |
| 10 | Salt okunur sosyal istatistik | Gönderi metriklerini `research` tarayıcıdan okur, kullanıcıdan asla istenmez. |

Gerekçelerin tamamı: [`docs/ilkeler.md`](docs/ilkeler.md). Ajan başına araç ve klasör izinleri: [`docs/izinler.md`](docs/izinler.md).

## Hızlı başlangıç

[Claude Code](https://docs.claude.com/en/docs/claude-code) ve Python 3 gerekir (hook'lar yalnız standart kütüphaneyi kullanır).

1. **Şablonu çalışma alanınızın yanına klonlayın.**
   ```bash
   git clone https://github.com/armanberkcan/orchestratorAR---model-.git agent-harness
   ```
2. **Alt ajanları kurun** (ana oturum olan `orchestrator.md` hariç hepsi).
   ```bash
   mkdir -p ~/.claude/agents
   find agent-harness/agents -name '*.md' ! -name orchestrator.md -exec cp {} ~/.claude/agents/ \;
   ```
3. **Çalışma alanı kökünü hazırlayın** (`$WS` = çalışma alanı klasörünüz). `CLAUDE.md`, `agents/` ve `docs/` klasörlerini buradan içe aktarır.
   ```bash
   WS=~/my-workspace
   mkdir -p "$WS/orchestrator" "$WS/.claude/commands"
   cp -r agent-harness/agents agent-harness/docs agent-harness/hooks agent-harness/examples "$WS/"
   cp agent-harness/examples/CLAUDE.md "$WS/CLAUDE.md"
   cp agent-harness/examples/commands/haftalik.md "$WS/.claude/commands/"
   cp agent-harness/examples/{changelog,audit-cost,codex-notlari}.md "$WS/orchestrator/"
   echo "Son kontrol: $(date +%F)" > "$WS/orchestrator/lessons.md"
   ```
4. **Hook'ları ve izinleri etkinleştirin.** [`examples/settings.example.json`](examples/settings.example.json) dosyasını (`<PROJE_KÖKÜ>` yer tutucusunu kendi mutlak yolunuzla değiştirerek) `$WS/.claude/settings.json` ile birleştirin, ardından hook testlerini çalıştırın:
   ```bash
   python3 "$WS/hooks/test_hooks.py"
   ```
   Windows: izin kurallarında mutlak yol `//c/Users/<ad>/calisma-alani/**` biçiminde yazılır; `//C:/...` yazılırsa kural hata vermeden hiç eşleşmez (ör. `.env` reddi sessizce devre dışı kalır).
5. **Her ajana bir hafıza verin.** `$WS/<agent>/lessons.md` dosyasını oluşturun ([`examples/lessons.md`](examples/lessons.md) ile başlayabilirsiniz), ajan tanımını bu dosyaya yönlendirin ve onaysız öğrenmenin geri alınabilir kalması için çalışma alanında `git init` çalıştırın.
6. **Uyarlayın:** Her ajandaki `model` ve `tools` alanlarını planınıza göre ayarlayın. Yeni ajanlara açık bir `tools` listesi ya da `disallowedTools: Agent` verin.

Windows: Komutlar için Git Bash kullanın; `python3` Microsoft Store kısayolu olabilir (hook'lar sessizce devre dışı kalır), bu yüzden `settings.json`'da ve komutlarda `py -3` yazın.
Sıra önemli: önce hook dosyasını kopyalayın, sonra `settings.json` girdisini ekleyin; dosyası olmayan girdi ajan çağrılarını ve mesajları engelleyebilir.

## Depo yapısı

| Yol | İçerik |
|-----|--------|
| `agents/` | Orkestratör kimliği + 8 alt ajan tanımı (Claude Code biçiminde) |
| `docs/ortak-kurallar.md` | Tüm ajanlar için ortak kurallar: görev ve rapor biçimi, yetki/onay, öğrenme, zehirli ders, çöp kutusuna silme, token kullanımı |
| `docs/pipeline.md` | Üretim hattı, denetim modları, içerik doğruluk kontrolü akışı |
| `docs/haftalik-kontrol.md` | Haftalık kontrol adımları (yalnız kontrol günü okunur) |
| `docs/token-kurallari.md` | Token kuralları |
| `docs/ilkeler.md` | İlkelerin tam hali |
| `hooks/` | `audit_log.py`, `session_reminder.py`, `attest.py` (agent raporu ↔ git), `call_guard.py` (kim kimi çağırır), `pr_watch.py` (dış PR takibi, `gh` gerekir) + `test_hooks.py` |
| `docs/izinler.md` | İzin tablosu: hangi ajan hangi aracı/klasörü kullanır |
| `examples/eval/` | Mini eval seti: 7 sabit görev + çıktıyı GEÇTİ/KALDI olarak kontrol eden `eval_kontrol.py` (LLM çağrısı yok) |
| `examples/teslim-dogrulama/` | Teslim öncesi doğrulama: rapor kontrolden geçerse hedefe atomik yazılır, geçmezse eski sürüm kalır (`teslim_kontrol.py` + test) |
| `examples/push-tarama/` | Push öncesi kişisel bilgi / sır taraması: izlenen dosyalar + push edilmemiş commit'ler (`push_tarama.py` + test, yasaklı liste şablonu) |
| `examples/` | `plan.md` (kabul kutulu plan şablonu), `CLAUDE.md`, `settings.example.json`, `/haftalik` komutu, mock `lessons.md`, `skill.md`, `changelog.md`, `audit-cost.md`, `codex-notlari.md` |

Hook'lar bilerek küçük tutulmuş referans sürümlerdir: hata durumunda engellemeden geçerler (fail open; tek istisna `call_guard.py`, izin kanıtlanamazsa reddeder) ve sandbox değildirler. Bunlara güvenmeden önce her dosyadaki açıklamaları okuyun. "Kalıcı silme yok" kuralını zorlayan hook ayrı depodadır: [agent-delete-sentry](https://github.com/armanberkcan/agent-delete-sentry).

### Rapor denetimi (`attest.py`)

- **Geri çevirir (ajan başına bir kez):** değişmemiş dosyayı değişti diye yazan, depoda olmayan bir commit'i gösteren ya da devir başlığı eksik rapor, gerekçesiyle ajana döner.
- **İkinci seferde geçirir:** sorun sürüyorsa uyarı ana oturumun bağlamına girer. Bunun için `attest.py` dört olaya bağlıdır (`SubagentStop`, `PreToolUse`/`SubagentHandback`, `PostToolUse`/`Agent`, `UserPromptSubmit`); yalnız `SubagentStop` bağlanırsa uyarıyı ana oturum görmez.
- **Belirsizse geçirir:** git dışı ya da ignore'lu dosya, başka klasörde çalışmış ajanın göreli yolu ve commit'i, sığ klon. Yani geçen rapor doğrulanmış sayılmaz.
- **Sınır:** "bir kez" kaydı geçici klasördeki bir işaret dosyasıdır; oraya yazabilen süreç işareti önceden koyarak ilk reddi atlatabilir.
- Raporda yazmayan değişiklik geri çevrilmez, yalnız kullanıcıya uyarı olur (aynı depoda paralel ajan çalışıyor olabilir).

### Kim kimi çağırır (`call_guard.py`)

- **Tek kaynak ajan tanımıdır:** `tools: Agent(codex-bridge)` yazan ajan yalnız onu çağırabilir. Claude Code bu parantezi alt ajanda uygulamaz (2.1.358'de denendi), hook uygular. Yeni izin için yalnız tanımdaki satırı değiştirin.
- Tanım önce `$CLAUDE_PROJECT_DIR/.claude/agents/<ajan>.md`, sonra `~/.claude/agents/<ajan>.md` yolunda aranır; dosya adı ve `name:` alanı ajan adıyla aynı olmalıdır, yoksa çağrı reddedilir. Parantezsiz `Agent` izin sayılmaz.
- **Tanım bulunamaz ya da okunamazsa çağrı reddedilir:** izin kanıtlanamıyor. Bu yüzden yerleşik ajanlar (`general-purpose` gibi) ve eklenti ajanları alt ajandan başka ajan çağıramaz.
- **Sınır:** projedeki tanım kullanıcınınkini ezer; `.claude/agents` klasörlerine yazabilen ajan (kabuktan da) kendi iznini genişletebilir. Örnek ayar proje `.claude/**` düzenlemesini onaya bağlar; kabuk yazımını ve `~/.claude/agents`'ı kapsamaz.
- Ana oturum serbesttir. Çalışan ajana mesaj (`SendMessage`) ve kabuktan `claude -p` denetlenmez; `[DENETİM]` etiketi şartı da yalnız kuraldır.

## Teşekkür ve lisans

Kendi kendine öğrenen hafıza ve skill tarifi fikri [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) (MIT) projesinden esinlenmiştir; kod kopyalanmamıştır.

Sürüm geçmişi: [`CHANGELOG.md`](CHANGELOG.md). Katkı: [`CONTRIBUTING.md`](CONTRIBUTING.md). Güvenlik açığı bildirimi: [`SECURITY.md`](SECURITY.md).

[MIT Lisansı](LICENSE) ile yayımlanmıştır.
