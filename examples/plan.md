# <Proje> — Plan
*Şablon. Orta/büyük işte koddan önce doldurulur: orchestrator kullanıcıya 5-6 kısa soru sorar (tarif tek mesajsa
cevapları kendisi çıkarır, varsayım olarak yazar, kullanıcı onaylar); dosyayı `developer` yazar. Tek sayfa.*

## 1. Amaç ve kim kullanacak
(2 cümle)

## 2. Kapsam
- **İçi:**
- **Dışı (boş bırakılamaz):** listede olmayan özellik eklenmez; ekleme yalnız orchestrator + kullanıcı kararıyla (8'e yazılır).

## 3. Parçalar (2-3; her parça yeni agent, bu dosyadan devam)
### Parça 1: <ad>
Kullanıcı: "... yapabilmeliyim."
- [ ] <girdi> → <beklenen>

Agent yalnız kutuyu işaretler, kriteri değiştirmez (değişiklik orchestrator + kullanıcı).

## 4. Öncelik sırası
Parça sırası + neden (tek satır).

## 5. İlk sürüm "bitti" tanımı
Hangi parçalar + kapılar yeşil ([`docs/pipeline.md`](../docs/pipeline.md)). Sürüm etiketi: vX.Y.Z.

## 6. Açık sorular / varsayımlar
-

## 7. Teknik (boş bırakılamaz; geliştirici koddan önce okur)
- **Teknoloji:** dil, kütüphaneler (sürüm sabit), yeni bağımlılık kuralı.
- **Mimari:** dosyalar/modüller ve görevleri; yeni özellik nereye eklenir.
- **Veri ve dış bağlantılar:** veri biçimi, hangi servise ne gider.
- **Güvenlik sınırları:** ağ, yazılan dosyalar, gizli bilgi.
- **Bilinen sınırlar.**

## 8. Değişiklik günlüğü
| Tarih | Ne değişti | Neden (geri bildirim) | Onay |
|-------|-----------|------------------------|------|
