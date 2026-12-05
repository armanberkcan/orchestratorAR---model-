"""SessionStart hook: haftalık kontrol ve eksik sosyal medya sayıları için kısa hatırlatma (stdout -> bağlam).

Okunan: `orchestrator/lessons.md` (`Son kontrol: YYYY-MM-DD`), `content/published.md` (yayın tablosu). Ağ yok.
Hiçbir şey yoksa çıktı yok; her hata sessiz (exit 0).
"""
import os
import re
import sys
from datetime import datetime, timedelta

ESKI = timedelta(days=7)  # 7 günden eski yayın artık sorulmaz


def yol(*p):
    return os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), *p)


def oku(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def haftalik(metin, simdi):
    """Son kontrol bu haftanın Pazartesi'sinden önceyse hatırlat."""
    m = re.search(r"Son kontrol: (\d{4}-\d{2}-\d{2})", metin)
    son = datetime.strptime(m[1], "%Y-%m-%d").date()
    pazartesi = simdi.date() - timedelta(days=simdi.weekday())
    return [f"Haftalık kontrol zamanı (son: {m[1]}) -> /haftalik yaz"] if son < pazartesi else []


def eksik_sayilar(metin, simdi):
    """Tablo: | YYYY-MM-DD | başlık | 24s | 72s |. 24 saati geçip sayısı boş olan son 7 günün yayınları."""
    eksik = []
    for s in metin.splitlines():
        h = [c.strip() for c in s.strip().strip("|").split("|")]
        if len(h) < 4 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", h[0]):
            continue
        gecen = simdi - datetime.strptime(h[0], "%Y-%m-%d")
        if (timedelta(hours=24) <= gecen < ESKI and not h[2]) or (timedelta(hours=72) <= gecen < ESKI and not h[3]):
            eksik.append(h[1][:35])
    return [f"Yayın sayısı eksik: {'; '.join(eksik)}"] if eksik else []


def hatirlatmalar(simdi):
    out = []
    for f, p in ((haftalik, yol("orchestrator", "lessons.md")), (eksik_sayilar, yol("content", "published.md"))):
        try:
            out += f(oku(p), simdi)
        except Exception:
            pass  # dosya yok / format değişti: o bölüm sessiz
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        out = hatirlatmalar(datetime.now())
        if out:
            print("Hatırlatma:\n" + "\n".join(out))
            if any("sayı" in s for s in out):
                print("Sayıları kullanıcıya SORMA: research tarayıcıda salt-okur alır, tabloya yazar.")
    except Exception:
        pass
    sys.exit(0)


if __name__ == "__main__":
    main()
