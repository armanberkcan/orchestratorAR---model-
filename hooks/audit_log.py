"""SubagentStop hook: denetim agent'ı bitince `orchestrator/audit-cost.md` tablosuna bir satır ekler.

Agent'lar: `security`, `qa` her zaman; `research` yalnız görev metni `[DENETİM]` ile başlıyorsa.
Token = transcript'teki son assistant usage (input + önbellek okuma + önbellek yazma) = agent'ın bağlam boyu.
Satırı hook yazar; orchestrator elle eklemez (çift satır olur). Tablo dosyanın sonunda değilse yazmaz.
Her hata sessiz (exit 0, fail-open): kayıt kaçabilir, agent'ın durması engellenmez. Ağ yok.
"""
import json
import os
import re
import sys
from datetime import date

DENETCI = {"security", "qa"}
ETIKET = "[DENETİM]"


def dosya_yolu():
    kok = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    return os.path.join(kok, "orchestrator", "audit-cost.md")


def transcript_ozeti(yol):
    """(ilk görev metni, kullanıcı istem sayısı, son bağlam tokenı)."""
    gorev, istem, token = "", 0, 0
    with open(yol, encoding="utf-8") as f:
        for s in f:
            k = json.loads(s)
            m = k.get("message") or {}
            if k.get("type") == "user" and isinstance(m.get("content"), str) and not k.get("isMeta"):
                istem += 1
                gorev = gorev or m["content"]
            u = m.get("usage") if k.get("type") == "assistant" else None
            if u:
                token = (u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                         + u.get("cache_creation_input_tokens", 0))
    return gorev, istem, token


def satir(veri, bugun):
    """Eklenecek tablo satırı ya da None."""
    ajan = (veri.get("agent_type") or "").split(":")[-1]
    if ajan not in DENETCI and ajan != "research":
        return None
    gorev, istem, token = transcript_ozeti(veri.get("agent_transcript_path") or "")
    if ajan == "research" and not gorev.lstrip().startswith(ETIKET):
        return None
    ad = re.sub(r"\s*[|\r\n]+\s*", " ", gorev[:60]).strip()  # tabloyu bozacak | ve satır sonu temizlenir
    yontem = "yeni agent" if istem <= 1 else "sürdürüldü"
    return f"| {bugun:%Y-%m-%d} | {ad} ({ajan}) | {yontem} | {token} | ? |"


def ekle(dosya, s):
    """Yalnız tablo dosyanın sonundaysa ekler.
    shortcut: dosya kilidi yok; aynı anda biten iki denetimde satır nadiren karışabilir, sık paralel denetimde kilit ekleyin."""
    with open(dosya, encoding="utf-8") as f:
        metin = f.read()
    if not metin.rstrip("\n").rsplit("\n", 1)[-1].startswith("|"):
        return False
    with open(dosya, "a", encoding="utf-8") as f:
        f.write(("" if metin.endswith("\n") else "\n") + s + "\n")
    return True


def main():
    try:
        veri = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        # attest.py agent'ı bir kez geri gönderirse ikinci durma stop_hook_active taşır: ikinci satır yazılmaz
        s = None if veri.get("stop_hook_active") else satir(veri, date.today())
        if s:
            ekle(dosya_yolu(), s)
    except Exception:
        pass
    sys.exit(0)


if __name__ == "__main__":
    main()
