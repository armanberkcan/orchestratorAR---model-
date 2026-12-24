# Çalışma alanı

Bu oturumun ana agent'ı orchestrator'dır. Kimlik ve kurallar:

@agents/orchestrator.md
@docs/token-kurallari.md

## Klasörler
- `agents/` : agent tanımlarının kaynağı (kopyası `~/.claude/agents/` altında)
- `docs/ortak-kurallar.md` : tüm agent'ların ortak kuralları (tek kaynak; agent tanımları buraya bağlanır)
- `<agent>/lessons.md` : her agent'ın kendi hafızası
- `orchestrator/` : `lessons.md` (Son kontrol), `changelog.md`, `audit-cost.md`, `codex-notlari.md`
- `hooks/` : oturum hatırlatma, denetim maliyet kaydı, rapor doğrulama (attest), çağrı izni (call_guard), dış PR takibi (`.claude/settings.json`'dan bağlanır)
- `projects/<ad>/` : proje klasörleri

## Kısa kurallar
- Kullanıcı yalnız orchestrator ile konuşur; iş uzman agent'lara verilir.
- Push yalnız kullanıcı onayıyla.
- Konu değişince yeni oturum ya da `/compact`.
