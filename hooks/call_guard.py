"""PreToolUse(Agent) hook'u: alt ajan yalnız tanımındaki `tools: Agent(x)` listesindeki ajanı çağırabilir.

Claude Code bu parantezi alt ajanda uygulamaz (2.1.358'de denendi: listede olmayan ajan çalıştı); bu hook uygular.
İzin listesinin tek kaynağı ajan tanımıdır: önce $CLAUDE_PROJECT_DIR/.claude/agents, sonra ~/.claude/agents; dosya adı = `name:` = ajan adı.
Ana oturum (`agent_id` yok) serbesttir. Parantezsiz `Agent` izin sayılmaz.
Tanım bulunamaz/okunamazsa (yerleşik, eklenti ajanları dahil) ya da hook girdisi bozuksa çağrı REDDEDİLİR: izin kanıtlanamıyor.
Sınır: ajan tanımına yazabilen ajan kendi iznini genişletebilir (proje tanımı kullanıcınınkini ezer); yazmayı izin kurallarıyla kapatın.
Sınır: yalnız Agent aracına bakar; çalışan ajana mesaj (SendMessage) ve kabuktan `claude -p` kapsam dışı.
"""
import json
import os
import re
import sys


def izinliler(ajan):
    """Ajanın çağırabildikleri; tanım yoksa ya da `name:` başka ajanınsa None. Tanım okunamazsa OSError/ValueError."""
    if not re.fullmatch(r"[\w-]+", ajan):
        return None
    for kok in filter(None, (os.environ.get("CLAUDE_PROJECT_DIR"), os.path.expanduser("~"))):
        yol = os.path.join(kok, ".claude", "agents", ajan + ".md")
        if os.path.exists(yol):
            with open(yol, encoding="utf-8-sig") as f:
                on = re.match(r"---\n(.*?)\n---", f.read(), re.S)
            on = re.sub(r"(^|\s)#.*", "", on.group(1), flags=re.M) if on else ""
            if [a.strip(" \t'\"") for a in re.findall(r"^name:(.*)", on, re.M)] != [ajan]:
                return None
            tools = re.search(r"^tools:(.*(?:\n(?:[ \t-].*)?)*)", on, re.M)  # yalnız `tools`; disallowedTools sayılmaz
            return {a.strip() for p in re.findall(r"\bAgent\(([^)]*)\)", tools.group(1) if tools else "") for a in p.split(",") if a.strip()}
    return None


def ret(veri):
    """Ret gerekçesi ya da None (izinli)."""
    if not veri.get("agent_id"):
        return None
    ajan = veri.get("agent_type") or "?"
    hedef = veri["tool_input"].get("subagent_type") or "general-purpose"
    try:
        izin = izinliler(ajan)
    except (OSError, ValueError):
        izin = None
    if izin and hedef in izin:
        return None
    neden = "tanım dosyası bulunamadı, okunamadı ya da `name:` alanı uyuşmuyor" if izin is None else "izinli: " + (", ".join(sorted(izin)) or "hiçbiri")
    return (f"`{ajan}` ajanı `{hedef}` ajanını çağıramaz ({neden}). Başka yoldan çağırmayı deneme; "
            "işi kendi araçlarınla bitir ya da bu ihtiyacı raporunda ana oturuma yaz.")


def main():
    try:
        neden = ret(json.loads(sys.stdin.buffer.read().decode("utf-8")))
    except Exception as e:
        sys.stderr.buffer.write(f"call_guard: çağrı denetlenemedi ({type(e).__name__}), reddedildi".encode("utf-8"))
        sys.exit(2)
    if neden:
        sys.stdout.buffer.write(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": neden}}, ensure_ascii=False).encode("utf-8"))


if __name__ == "__main__":
    main()
