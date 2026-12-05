# Orchestrator kural geçmişi (mock örnek)
*Her oturumda YÜKLENMEZ. Kural metni kimlik/ortak kural dosyalarında; tarih, gerekçe ve kullanıcı alıntısı burada,
tek satır. Böylece her oturumda yüklenen dosyalar kısa kalır, "neden böyle?" sorusunun cevabı kaybolmaz.*

## 2026-02-09
- Ortak agent kuralları `docs/ortak-kurallar.md`'ye toplandı (öğrenme paragrafı 5 tanımda kopyaydı, ikisi çelişiyordu).
- İçerik taslağı denetimi agent'lar arasında: `content-research` → `research` yalnız `[DENETİM]` etiketiyle. Maliyeti hook yazar.

## 2026-02-02
- Denetim her tur yeni agent. Kullanıcı: "kendi önerisini denetleyen hatayı görmüyor". Maliyet kaydedilir, 5 turdan sonra karşılaştırılır.
- Sosyal medya sayıları kullanıcıya sorulmaz; `research` tarayıcıda salt-okur alır.
