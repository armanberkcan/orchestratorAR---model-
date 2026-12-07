# Değişiklik günlüğü

Şablonun sürüm geçmişi; en yeni üstte. Ajanların kendi kural geçmişi için örnek: [`examples/changelog.md`](examples/changelog.md).

## Yayımlanmamış

### Eklendi
- **Mini eval seti:** [`examples/eval/`](examples/eval/) 5 sabit görev (araştırma raporu, kod düzeltme, dosya arama, ders kaydı, delege), sahte girdi, ölçütler ve geçti/kaldı kuralı; `eval_kontrol.py` çıktı dosyasını okuyup görev başına GEÇTİ/KALDI ve toplam yazar (+ `test_eval_kontrol.py`).
- **Teslim öncesi doğrulama:** [`examples/teslim-dogrulama/`](examples/teslim-dogrulama/) `teslim_kontrol.py` aday raporu kontrol eder (`## Özet` dolu mu, kaynak linki var mı); geçerse geçici dosya + `os.replace` ile hedefe atomik yazar, geçmezse eski sürüm kalır ve nedeni yazılır (+ `test_teslim_kontrol.py`, geçen/kalan örnek adaylar).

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
