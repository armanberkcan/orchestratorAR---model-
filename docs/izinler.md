# İzin tablosu

Hangi ajan hangi aracı kullanır, nereyi okur, nereye yazar. **Araçlar** sütunu ajan tanımındaki `tools` alanıyla uygulanır (kod); **klasör** sınırları ajan talimatıyla ve [`examples/settings.example.json`](../examples/settings.example.json) içindeki oturum geneli izin kurallarıyla desteklenir. Claude Code'da izin kuralları ajan başına değil oturum genelidir; ajana özel sınırın asıl dayanağı `tools` listesidir.

Yollar çalışma alanı köküne (`<PROJE_KÖKÜ>`) göredir. Windows: izin kurallarında mutlak yol `//c/Users/<ad>/calisma-alani/**` biçiminde yazılır; `//C:/...` yazılırsa kural hata vermeden hiç eşleşmez (ör. `.env` reddi sessizce devre dışı kalır).

| Ajan | Model | Araçlar | Okur | Yazar | Ajan çağırır |
|------|-------|---------|------|-------|--------------|
| orchestrator (ana oturum) | - | oturumun tüm araçları | her yer | yalnız talimat/hafıza: `orchestrator/`, `<agent>/lessons.md` | hepsi |
| developer | opus | Read, Grep, Glob, Bash, Edit, Write | her yer | `projects/<ad>/`, `developer/lessons.md`, `developer/skills/` | - |
| qa | opus | Read, Grep, Glob, Bash, Edit, Write | her yer | `projects/<ad>/tests/`, `qa/lessons.md` | - |
| security | opus | Read, Grep, Glob | her yer | - (salt okunur; bulgular raporla döner) | - |
| research | sonnet | WebSearch, WebFetch, Read, Grep, Glob, Write | her yer + web | yalnız `reports/` | `codex-bridge` |
| content-research | sonnet | WebSearch, WebFetch, Read, Grep, Glob, Edit, Write | her yer + web | `content/`, `content-research/lessons.md` | `research` (yalnız `[DENETİM]`) |
| video | inherit | Read, Grep, Glob, Edit, Write, Bash | her yer | proje klasörü, `video/lessons.md` | - (`disallowedTools: Agent`) |
| file-search | haiku | Read, Grep, Glob | her yer | - (salt okunur) | - |
| codex-bridge | haiku | Bash, Read | `reports/codex-*.task.txt` | `reports/codex-*.md` (Codex salt okunur sandbox) | - |

## Herkes için ortak

| Kural | Nasıl uygulanır |
|-------|-----------------|
| Kalıcı silme yok | [agent-delete-sentry](https://github.com/armanberkcan/agent-delete-sentry) (ayrı kurulur; PreToolUse hook'u) |
| `git push` onay ister | `permissions.ask` |
| `.claude/`, `hooks/`, `agents/` değişikliği onay ister | `permissions.ask` + orkestratörün değişmez sınırları |
| `.env`, SSH anahtarları, Codex giriş dosyası okunmaz | `permissions.deny` |
| Denetim maliyeti kaydı (`security`, `qa`, `[DENETİM]` research) | `hooks/audit_log.py` (SubagentStop) |
| Alt ajan yalnız "Ajan çağırır" sütunundakini çağırır | `hooks/call_guard.py` (PreToolUse; tanımdaki `tools: Agent(x)` okunur, tanım yoksa ret) |
| Agent raporu git'le tutarlı mı, devir şablonu tam mı | `hooks/attest.py` (kesin yanlış ya da eksik raporu bir kez geri çevirir; sürerse uyarı ana oturuma gider) |
| Dış PR/issue takibi (yeni yorum, merge, kapanış) | `hooks/pr_watch.py` (SessionStart; salt-okur `gh`) |
| Push öncesi kişisel bilgi / sır | `examples/push-tarama/push_tarama.py` (elle ya da agent, push'tan önce) |
