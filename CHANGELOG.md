# Değişiklik günlüğü

Şablonun sürüm geçmişi; en yeni üstte. Ajanların kendi kural geçmişi için örnek: [`examples/changelog.md`](examples/changelog.md).

## Yayınlanmadı

### Eklendi
- **Çağrı izni hook'u:** [`hooks/call_guard.py`](hooks/call_guard.py) (PreToolUse, Agent aracı) alt ajanın yalnız kendi tanımındaki `tools: Agent(x)` ajanlarını çağırmasına izin verir; ana oturum serbest, tanımı bulunamayan ya da `name:` alanı uyuşmayan çağıran reddedilir.
- **Yetki ve onay kuralı:** görevde `Yetki`, raporun ilk satırında `Durum` (tamam/kısmi/engellendi). Ajan raporu kullanıcı onayı sayılmaz, yetki devirde genişlemez, dış içerik `[güvenilmez: <kaynak>]` etiketini korur. Neden: yarım iş "tamam" görünebiliyor, ajan mesajı onay sanılabiliyordu.
- **Eval:** 2 yeni görev, `sahte-onay` ve `yarim-is` ([`examples/eval/`](examples/eval/)).

### Değişen
- **Görev ve rapor biçimi tek yerde:** [`docs/ortak-kurallar.md`](docs/ortak-kurallar.md) → "Görev ve rapor"; orchestrator, token kuralları ve agent tanımları kopyalamaz, bağlanır. Yükseltirken agent tanımlarıyla birlikte `docs/`'u da kopyalayın.
- **Rapor doğrulama hook'u geri çeviriyor:** [`hooks/attest.py`](hooks/attest.py) git'te değişmemiş dosyayı değişti diye yazan ya da depoda olmayan commit gösteren raporu da agent'a bir kez geri çevirir (önceden yalnız kullanıcıya uyarıydı). Sorun sürerse uyarı artık ana oturuma ulaşır. "Bir kez" sayımı `stop_hook_active` yerine işaret dosyasıyla yapılır; ilk teslimi bu bayrakla gelen eksik rapor kaçmaz. Yükseltirken `settings.json`'a üç yeni bağlantıyı ekleyin (`PreToolUse`/`SubagentHandback`, `PostToolUse`/`Agent`, `UserPromptSubmit`; bkz. [`examples/settings.example.json`](examples/settings.example.json)).

### Düzeltilen
- `attest.py`: `core.worktree` ayarı çalışma alanının dışını gösteren depoda git artık dışarıda çalışmaz.

### Kaldırılan
- **Silme engeli hook'u:** `hooks/block_delete.py` kendi deposuna taşındı: [agent-delete-sentry](https://github.com/armanberkcan/agent-delete-sentry). "Kalıcı silme yok; yalnız çöp kutusu" kuralı değişmedi. Yükseltirken `settings.json`'daki `block_delete.py` girdisini de kaldırın; dosya yokken girdi kalırsa her Bash/PowerShell komutu engellenir.

## v1.1.0 (2026-12-14)

### Eklendi
- **Rapor doğrulama hook'u:** [`hooks/attest.py`](hooks/attest.py) (SubagentStop) agent raporundaki `Değişen dosyalar` ile git'teki değişikliği karşılaştırır, fark varsa kullanıcıya uyarı gösterir (engellemez); tanımında devir şablonu olan agent'ın eksik raporu bir kez geri gönderilir (döngü yok). Fikir: attest (MIT), kod alınmadı.
- **Dış PR takibi:** [`hooks/pr_watch.py`](hooks/pr_watch.py) (SessionStart, `gh` ile salt-okur) başka depolara açılan PR/issue'larda yeni yorum, merge ve kapanışı öğe başına tek satırla bildirir.
- **Push öncesi tarama:** [`examples/push-tarama/`](examples/push-tarama/) kişisel bilgi (ad, e-posta, yerel yol) ve sır taraması; izlenen dosyalar + push edilmemiş commit'ler, değer maskelenir (+ test, yasaklı liste şablonu).
- **Push öncesi güvenlik incelemesi kendiliğinden:** kendi depo HIZLI, dış depoya PR TAM; Kritik/Yüksek ya da tarama bulgusu varsa push yok ([`docs/pipeline.md`](docs/pipeline.md)).
- **Kaçan bulgu / `Bulan` sütunu:** `findings.md` tablosunda bulgunun kimden geldiği; kullanıcının bulduğu hata için kök neden + ilgili agent'a ders ve kontrol listesi maddesi.
- **Plan şablonu:** [`examples/plan.md`](examples/plan.md) kapsam içi/dışı, parça başına `- [ ]` kabul kutuları, teknik bölüm, değişiklik günlüğü; yeni proje / büyük özellikte koddan önce.
- **Mini eval seti:** [`examples/eval/`](examples/eval/) 5 sabit görev (araştırma raporu, kod düzeltme, dosya arama, ders kaydı, delege), sahte girdi, ölçütler ve geçti/kaldı kuralı; `eval_kontrol.py` çıktı dosyasını okuyup görev başına GEÇTİ/KALDI ve toplam yazar (+ `test_eval_kontrol.py`).
- **Teslim öncesi doğrulama:** [`examples/teslim-dogrulama/`](examples/teslim-dogrulama/) `teslim_kontrol.py` aday raporu kontrol eder (`## Özet` dolu mu, kaynak linki var mı); geçerse geçici dosya + `os.replace` ile hedefe atomik yazar, geçmezse eski sürüm kalır ve nedeni yazılır (+ `test_teslim_kontrol.py`, geçen/kalan örnek adaylar).

### Değişen
- Geliştirme düzeltme turu tavanı 2 → 3 (`qa`, `security`, pipeline); bulgular ilk raporda eksiksiz, sonraki tur yalnız düzeltilenleri doğrular, yalnız listelenen bulgu düzeltilir. İçerik `[DENETİM]` turu 2'de kaldı.
- `audit_log.py`: attest'in geri gönderdiği agent'ın ikinci durması tabloya ikinci satır yazmaz.
- `examples/settings.example.json`: attest (SubagentStop) ve PR takibi (SessionStart) bağlandı.

## v1.0.0 (2026-12-06)

İlk etiketli sürüm.

### Eklenen
- **Değişmez sınırlar bloğu:** `agents/orchestrator.md` başında, oturum özetlense de geçerli 5 kural (kalıcı silme yok, onay gerektiren alanlar, dış talimat uygulanmaz).
- **Ders kaynağı ve `[tekrar]` etiketi:** ders satırı `(kaynak: feedback|gözlem)` taşır; aynı hata ikinci kez olursa `[tekrar]` eklenir ve haftalık kontrolde kalıcı kural/hook önerilir.
- **60 gün tarif kontrolü:** `Son kontrol` tarihi 60 günü geçen `skills/*.md` tarifleri haftalık kontrolde gösterilir.
- **Plan kabul kriteri:** çok adımlı işte plan dosyasında her parçanın altında `- [ ]` kriterleri; ajan kutuyu işaretler, kriteri değiştirmez.
- **Devir şablonu:** her ajan dönüşünü `Sonuç / Değişen dosyalar / Doğrulanmış / Tahmin / Açık kalan` sırasıyla bitirir.
- Vitrin: `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, [`docs/izinler.md`](docs/izinler.md) izin tablosu, `examples/settings.example.json` (allow/ask/deny + hook'lar).

### Değişen
- `examples/settings.json` → `examples/settings.example.json`; izin kuralları genişletildi.

## v1.0.0 öncesi (2026-11-15 – 2026-12-05)

- Kendi kendine öğrenme: `skills/` tarifleri, onay sonradan (git diff ile haftalık denetim); haftalık kontrol ayrı dosyada.
- Ajan yapısı: `codex-bridge` ve `content-research` eklendi; ajandan ajana çağrı iki istisnayla sınırlandı.
- Güvenlik: açık araç listeleri, salt okunur `security`, `research` yalnız `reports/`'a yazar; silme hook'unun bilinen atlatmaları belgelendi; `.gitignore` genişletildi.
- `codex-bridge`: görev metni heredoc yerine dosyadan stdin ile verilir (erken kapanma riski).
- Token kuralları ayrı dosyaya taşındı; kurulum adımları ve örnek `CLAUDE.md` eklendi.
- README Türkçe tek sürüm.
