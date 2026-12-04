# Haftalık kontrol

Kural: öğrenme (ders/skill yazma) onaysız, sonradan denetlenir; silme/hafıza temizliği ve token/ayar değişikliği
kullanıcı onaylı.

Yalnız kontrol günü okunur; her oturumda yüklenmez (bağlam küçük kalır). Tetik: orchestrator hafızasındaki
`Son kontrol: <tarih>` satırından (`<çalışma-alanı>/orchestrator/lessons.md`) 7+ gün geçtiyse oturum başında kullanıcıya hatırlatılır.

1. **Ders denetimi:** Agent klasörlerinin git deposunda son kontrolden beri eklenenlere `git diff` ile bakılır.
   Kullanıcıya yalnız şunlar gösterilir: `[?]` işaretli satırlar, yeni `skills/*.md` adları ve yasak alana
   (hook, settings, izin, güvenlik kuralı, agent tanımı) agent'ın kendisinin dokunduğu yerler. Gerisi sorulmaz;
   yanlış madde `git checkout` ya da elle geri alınır, sonra commit.
2. **Hafıza temizliği:** Her `lessons.md`'de eskiyen, çelişen, tekrar eden satırlar listelenir; kullanıcı onaylayınca
   birleştirilir/silinir. Kalıcı hale gelen ders agent tanımına taşınır (kullanıcı onayıyla).
3. **Kapılar:** Pre-commit sır taraması ve testler her projede çalışıyor mu? Bağımlılık denetimi; otomatik `--force` yok.
4. **Token:** Kullanım özetinde en pahalı agent'ı bul; somut değişiklik öner (görev şablonu, araç listesi, okuma
   kuralı), onayla uygula. Deneme amaçlı ayar değişikliğini önce/sonra ölç; düşmediyse geri al.
5. Sonunda `Son kontrol` tarihini güncelle.
