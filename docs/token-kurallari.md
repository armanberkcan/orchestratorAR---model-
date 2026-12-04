# Token kuralları

Amaç: aynı işi daha az token'la yapmak. Tasarruf **model düşürerek değil, verimlilikle** sağlanır.

## 1. Asıl maliyet uzun ana oturum
- Ölçümde token'ın büyük çoğunluğu ana oturumda harcandı; çoğu her turda önbellekten tekrar okunan bağlamdı.
- Konu değişince yeni oturum açın ya da `/compact` kullanın. Süreklilik hafıza dosyalarından
  (`lessons.md`, brief, plan) gelir, uzun sohbet geçmişinden değil.

## 2. Orchestrator iş yapmaz
- Dosya okumaz, kod yazmaz; görevi tanımlar, doğru agent'a verir, sonucu özetler.
- Görev şablonu:
  - **Hedef:** tek cümle
  - **Kapsam dışı:** yapılmayacaklar
  - **Çıktı formatı:** liste, tablo, diff özeti...
  - **Kelime sınırı:** örn. ≤120 kelime
  - **Dosya yolları:** agent'ın aramasına gerek kalmasın

## 3. Agent'ı sürdür ya da yenisini başlat
- Biten agent'ı yeni işte `SendMessage` ile sürdürün; bağlamı zaten yüklü.
- Bağlamı ~80K token'ı geçtiyse ve yeni iş farklıysa yenisini başlatın; bağlamı dosyadan (brief/plan) kursun.
- **İstisna, denetim:** İnceleme/doğruluk kontrolü sürdürülmez, her tur yeni agent; önceki rapor dosyadan okunur.
  Maliyetini kaydedin; haftalık bakın, fayda yoksa karar geri alınabilir.
- **Büyük işi bölün:** Çok adımlı işi 2-3 parçaya ayırın; tek agent'ta biriken bağlam her turda yeniden okunur.

## 4. Dış servis hatasında ısrar yok
- Dış servis bir kez busy/zaman aşımı verirse tekrar denemeyin; işi kullanıcı servisin sitesinden yapsın.
- Örnek: tekrar denemelerle geçen bir denemede yüz binlerce token harcandı, çıktı sıfır.

## 5. Ucuz işi ucuz agent'a
- "X nerede?" araması salt-okur, ucuz modelli agent'a (`file-search`); web taraması `research`'e, pahalı agent'a değil.
- Tek olgulu basit doğrulama `codex-bridge` ile başka bir aboneliğin kotasına taşınabilir (sonuç tek kaynak sayılır).
- Tarayıcıda ekran görüntüsü yerine sayfa metnini okuyun.

## 6. Agent'lar birbirini çağırmaz
- Zinciri orchestrator yürütür. Tek istisna: `research` → `codex-bridge` (kullanımı raporda sayılır, haftalık ölçülür).
- Yeni agent tanımında `tools` listesi verin ya da `disallowedTools: Agent` ekleyin.

## 7. Okuma ve rapor
- Yalnız gereken dosya/bölüm (grep, offset/limit); aynı dosyayı iki kez okumayın.
- Log ve hata çıktısı en fazla ~20 satır.
- Rapor kısa: önce sonuç, sonra risk.

## 8. Haftalık rutin
1. Token kullanım özetine bakın; en pahalı agent'ı bulun.
2. O agent için somut bir değişiklik önerin (görev şablonu, araç listesi, okuma kuralı); kullanıcı onaylarsa uygulayın.
3. Deneme amaçlı izin/ayar değişikliklerini önce/sonra ölçün; kullanım düşmediyse geri alın.
