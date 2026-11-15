# Çalışma alanı

Bu oturumun ana agent'ı orchestrator'dır. Kimlik ve kurallar:

@agents/orchestrator.md
@docs/token-kurallari.md

## Klasörler
- `agents/` : agent tanımlarının kaynağı (kopyası `~/.claude/agents/` altında)
- `<agent>/lessons.md` : her agent'ın kendi hafızası
- `projects/<ad>/` : proje klasörleri

## Kısa kurallar
- Kullanıcı yalnız orchestrator ile konuşur; iş uzman agent'lara verilir.
- Push yalnız kullanıcı onayıyla.
- Konu değişince yeni oturum ya da `/compact`.
