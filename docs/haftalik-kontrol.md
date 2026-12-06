# Haftalık kontrol

Kural: öğrenme (ders/skill yazma) onaysız, sonradan denetlenir; silme/hafıza temizliği ve token/ayar değişikliği
kullanıcı onaylı.

Yalnız kontrol günü okunur; her oturumda yüklenmez (bağlam küçük kalır). Tetik: orchestrator hafızasındaki
`Son kontrol: <tarih>` satırı (`<çalışma-alanı>/orchestrator/lessons.md`) bu haftanın Pazartesi'sinden önceyse
`hooks/session_reminder.py` oturum başında hatırlatır; kullanıcı `/haftalik` yazar (`examples/commands/haftalik.md`).

1. **Ders denetimi:** Agent klasörlerinin git deposunda son kontrolden beri eklenenlere `git diff` ile bakılır.
   Kullanıcıya yalnız şunlar gösterilir: `[?]` işaretli satırlar, `[tekrar]` satırları (her biri için kalıcı
   kural/hook önerisiyle), `Son kontrol` tarihi 60 günü geçmiş `skills/*.md`'ler (agent sonraki kullanımda doğrulayıp
   tarihi günceller), yeni `skills/*.md` adları ve yasak alana
   (hook, settings, izin, güvenlik kuralı, agent tanımı) agent'ın kendisinin dokunduğu yerler. Gerisi sorulmaz;
   yanlış madde `git checkout` ya da elle geri alınır, sonra commit.
2. **Hafıza temizliği:** Her `lessons.md`'de eskiyen, çelişen, tekrar eden ya da başka dosyada zaten olan satırlar
   listelenir; kullanıcı onaylayınca silinir/taşınır (agent'ın kendi satırlarını anlamı korunarak birleştirmesi onaysızdır,
   bkz. `ortak-kurallar.md`). Kalıcı hale gelen ders agent tanımına taşınır (kullanıcı onayıyla).
3. **Kapılar:** Pre-commit sır taraması ve testler her projede çalışıyor mu? Bağımlılık denetimi; otomatik `--force` yok.
4. **Token:** Kullanım özetinde en pahalı agent'ı bul; somut değişiklik öner (görev şablonu, araç listesi, okuma
   kuralı), onayla uygula. Deneme amaçlı ayar değişikliğini önce/sonra ölç; düşmediyse geri al.
5. **Denetim maliyeti:** `orchestrator/audit-cost.md`'de en az 5 yeni-agent satırı varsa sürdürme yöntemiyle karşılaştır
   (ortalama token + kaçırılan hata); fark yoksa kullanıcıya dönmeyi öner. `research` raporlarındaki `Codex: N` ile
   köprünün faydasına bak; kullanılmıyorsa istisnayı kaldırmayı öner.
6. **Açık bulgular:** Güvenlik/QA bulgu dosyalarındaki açık satırları proje başına sade listele; kullanıcının seçtiklerini
   "önce hâlâ geçerli mi bak, düzelt, durumu güncelle" diye tek görevde `developer`'a ver.
7. **Çöp kutusu:** Haftanın silinen dosyalarını (ad, eski yer, tarih) listele; kalıcı boşaltma yalnız kullanıcı onayıyla.
8. Sonunda `Son kontrol` tarihini güncelle.
