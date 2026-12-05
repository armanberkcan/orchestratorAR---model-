# Denetim maliyeti: yeni agent mı, sürdürme mi? (mock örnek)

Karar: denetim/kontrol her tur yeni agent'la. Satırı `hooks/audit_log.py` (SubagentStop) yazar; orchestrator elle eklemez.
Token = agent'ın bitişteki bağlam boyu. Bulgu sütununu (`?`) orchestrator rapordan doldurur.
Karar kuralı: en az 5 yeni-agent denetiminden sonra haftalık kontrolde iki yöntem karşılaştırılır (ortalama token +
kaçırılan hata). Yeni agent belirgin pahalı ve bulgu farkı yoksa kullanıcıya sürdürmeye dönmek önerilir.
Kopyalayınca yeri: `<çalışma-alanı>/orchestrator/audit-cost.md`. Tablo dosyanın sonunda kalmalı.

| Tarih | İş | Yöntem | Token | Bulgu |
|---|---|---|---|---|
| 2026-01-14 | demo-app diff incelemesi (security) | yeni agent | 41200 | 1 |
| 2026-01-14 | [DENETİM] haftalık haber taslağı (research) | yeni agent | 23800 | 2 |
