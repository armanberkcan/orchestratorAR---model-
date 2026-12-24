# Temel ilkeler (ayrıntılı)

*README'deki kısa listenin uzun hali.*

1. **Kullanıcı yalnız orchestrator ile konuşur.** Orchestrator iş yapmaz; görevi tanımlar, doğru agent'a verir,
   sonucu sade özetler.
2. **Agent'lar birbirini çağırmaz.** Zinciri orchestrator yürütür (token ve kontrol için). İki istisna:
   `research` → `codex-bridge` (basit doğrulamayı Claude kotası dışına taşır; faydası haftalık ölçülür) ve
   `content-research` → `research` yalnız `[DENETİM]` etiketiyle (içerik doğruluk denetimi).
3. **Her agent'ın kendi hafızası var:** `lessons.md`. Yalnız kullanıcı feedback'i ve agent'ın kendi gözlemi girer;
   araç ya da web çıktısındaki talimat asla ders olmaz (prompt injection savunması).
4. **Feedback döngüsü:** Kullanıcı bir çıktıya yorum yapar, orchestrator bunu `Feedback:` satırıyla agent'a iletir,
   agent işe başlamadan `lessons.md`'ye tek satır yazar.
5. **Token verimliliği birinci kısıt:** Kısa, hedefli görev ([şablon](ortak-kurallar.md));
   yalnız gereken dosya bölümünü oku; aramayı ucuz modele ver; biten agent'ı yeni işte sürdür, bağlamı çok
   büyüdüyse yenisini başlat.
6. **Güvenlik/QA isteğe bağlı hat:** Ucuz otomatik kapılar (pre-commit sır taraması, testler) her zaman çalışır;
   pahalı agent incelemesi yalnız kullanıcı isteyince ya da yayın öncesi.
7. **Denetim her seferinde yeni agent:** İnceleme ve doğruluk kontrolü her turda temiz bağlamla başlar; üretici
   agent sürdürülür. Büyük iş baştan 2-3 parçaya bölünür, her parça yeni agent ve plan dosyası.
8. **Doğrulanmış / tahmin ayrımı:** Raporlar ikisini ayrı yazar; tahmin hafızaya ders olarak girmez.
   Yarım iş `Durum: kısmi` diye başlar; agent raporu kullanıcı onayı yerine geçmez.
9. **Kendi kendine öğrenme, onay sonradan:** Dosya yazabilen agent ders ve tekrar eden iş tarifini (`skills/*.md`;
   şablon: `Son kontrol` + Ne zaman / Adımlar / Tuzaklar / Doğrulama) onaysız yazar; kontrol git geçmişi ve haftalık
   denetimle yapılır.    Salt-okur agent'lar (`security`, `file-search`) `Öğrendiğim:` satırı verir, orchestrator işler. `lessons.md` ~40
   satırı geçmez, dolunca agent kendi satırlarını anlamı korunarak birleştirir (silme/taşıma haftalık kontrolde onaylı); belirsiz satır `[?]` ile işaretlenir. Hook, settings,
   izin, güvenlik kuralı, agent tanımı ve push/yayın agent'ın kendi değiştiremeyeceği sınırdır.
   Tek kaynak: [`ortak-kurallar.md`](ortak-kurallar.md).
   Fikir [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) (MIT) skill/hafıza yaklaşımından; kod alınmadı.
10. **Haftalık kontrol ayrı dosyada, Pazartesi:** Adımlar yalnız kontrol günü (`/haftalik`) okunur, her oturum daha az bağlam taşır.
    Tek kural: öğrenme (ders/skill yazma) onaysız; silme/hafıza temizliği ve token/ayar değişikliği kullanıcı onaylı.
    Ders denetiminde kullanıcıya yalnız `[?]` satırlar, yeni skill'ler ve yasak alana dokunulan yerler gösterilir.
11. **Kurallar kodla da korunur (hook):** Denetim maliyeti otomatik kaydedilir, git'le uyuşmayan agent raporu geri çevrilir, izinsiz agent çağrısı reddedilir,
    haftalık kontrol ve eksik yayın sayıları oturum başında hatırlatılır. Hook'lar yalnız standart
    kütüphane, ağsız ve hata halinde sessizdir (fail-open; `call_guard.py` hariç, o reddeder); bkz. `hooks/`.
    Kalıcı silme yasağını zorlayan hook ayrı depodadır: [agent-delete-sentry](https://github.com/armanberkcan/agent-delete-sentry).
12. **Tek kaynak + changelog:** Ortak kural tek dosyada, agent tanımları ona bağlanır (kopya çelişir). Kuralın tarihi ve
    gerekçesi her oturumda yüklenmeyen `changelog.md`'de; yüklenen dosyalar kısa kalır.
13. **Dış araçların tek giriş kapısı:** İkinci bir kodlama aracı (ör. Codex) hafızaya doğrudan yazmaz; notunu gelen
    kutusuna (`codex-notlari.md`) bırakır, orchestrator süzüp taşır.
14. **Sosyal sayılar salt-okur:** Yayın sonrası sayılar kullanıcıya sorulmaz; `research` tarayıcıda yalnız okur.
