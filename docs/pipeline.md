# Üretim hattı

Pahalı adım (agent incelemesi) en sonda ve yalnız ucuz kapılar geçince.

| # | Aşama | Küçük iş | Orta/büyük iş |
|---|-------|----------|---------------|
| 1 | İş tanımı + kabul kriteri | 1-2 madde | Madde listesi + kısa plan |
| 2 | Dal | `main`'e commit | Kısa ömürlü `feat/<ad>` dalı |
| 3 | Geliştirme + küçük test | Her adımda commit | Her adımda commit |
| 4 | Kapılar (0 token) | Stop hook + pre-commit sır taraması | Aynı + bağımlılık denetimi |
| 5 | İnceleme (yalnız kullanıcı isteyince) | HIZLI-BİRLEŞİK (tek `qa`) | TAM: `security` + `qa` paralel |
| 6 | Birleştirme | - | Kapılar ve inceleme geçince merge |
| 7 | Push / yayın | Push öncesi tarama + `security` HIZLI | Push öncesi tarama + `security` (dış depoya PR: TAM) + kullanıcı onayı, sürüm etiketi + geri dönüş notu |
| 8 | Öğrenme (onaysız, sonradan kontrol) | Gerekirse `lessons.md`'ye tek satır | Aynı; tekrar eden işte `skills/` tarifi |

Kapı kırmızıyken iş bitmiş sayılmaz. En fazla 3 düzeltme turu; sonrası kullanıcı kararı. Yalnız listelenen bulgu düzeltilir.
Her inceleme turu yeni agent'la başlar (önceki bulgular dosyadan okunur). Çok adımlı iş 2-3 parçaya bölünür;
plan dosyasında ([`examples/plan.md`](../examples/plan.md) şablonu) her parçanın altında `- [ ]` kabul kriterleri olur,
agent yalnız kutuyu işaretler, kriteri değiştirmez. Yeni proje / büyük özellikte plan koddan önce yazılır.

## Push öncesi (kendiliğinden, kullanıcı istemeden)
1. [`examples/push-tarama/push_tarama.py`](../examples/push-tarama/) depoda çalışır: kişisel bilgi (ad, e-posta, yerel yol)
   ve sır; izlenen dosyalar + push edilmemiş commit'ler. Bulgu varsa push yok.
2. `security` incelemesi: kendi deponuz → HIZLI; başkasının deposuna PR → TAM. Kritik/Yüksek varsa push yok.
3. Push yalnız kullanıcı onayıyla. Açılan dış PR'ları `hooks/pr_watch.py` oturum başında izler (yeni yorum, merge, kapanış).

## Bulgu kaydı ve kaçan bulgu
Orchestrator `security`/`qa` bulgularını `findings.md`'ye işler; tablonun son sütunu `Bulan` (`security` | `qa` | `Kullanıcı`):

| Tarih | Proje | Hata | Seviye | Durum | Ders | Bulan |
|---|---|---|---|---|---|---|
| 2026-01-09 | ornek-site | Dar ekranda kaydet düğmesi klavyenin altında kalıyordu | Orta | Kapatıldı | Form testi klavye açıkken | Kullanıcı |

**Kaçan bulgu** = kullanıcının bulduğu hata (`Bulan = Kullanıcı`): incelemenin kaçırdığıdır. Orchestrator kök nedeni çıkarır
(hangi agent neden kaçırdı), o agent'ın `lessons.md`'sine ve kontrol listesine (`skills/` tarifi) birer madde ekler;
haftalık kontrolde `Kullanıcı` satırları sayılır (kalite ölçümü).

## İçerik yayını (X gönderisi vb.)
1. `content-research` taslağı yazar (kaynaklı, karakter sayısı betikle ölçülmüş).
2. **Doğruluk kontrolü:** `content-research` teslimden önce kendisi `research`'ü `[DENETİM]` etiketiyle çağırır; yeni
   `research` agent'ı taslağı kaynaklara karşı denetler, raporu `<ad>-denetim.md`'ye yazar: doğru / düzelt / çürük.
   Orchestrator aracı olmaz; maliyeti `hooks/audit_log.py` kaydeder.
3. Düzeltme taslak agent'ında yapılır; sonraki kontrol turu yine yeni `[DENETİM]` çağrısıyla (en fazla 2 tur).
4. Görsellerde dosya yolu, iç agent adı, kurum/kişi bilgisi yok; panolarda tahmin değil yalnız ölçülen sayı.
5. Yayın yalnız kullanıcı onayıyla; kontrolsüz yayın yok.
6. Yayın sonrası sayılar (24 s / 72 s) `research` tarafından tarayıcıda salt-okur alınır; kullanıcıya sorulmaz.

Token kuralları: [token-kurallari.md](token-kurallari.md).

## Haftalık bakım
Ayrı dosyada, yalnız kontrol günü okunur: [haftalik-kontrol.md](haftalik-kontrol.md).
