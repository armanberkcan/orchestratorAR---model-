"""SessionStart hook / komut: başka depolara açtığınız PR ve issue'larda yeni yorum, merge ve kapanışı tek satırla bildirir.

Kullanım: python3 hooks/pr_watch.py [--sessiz]   (--sessiz = hook: yeni yoksa tek satır; hata tek satır uyarı, exit 0)
Gerekir: `gh` (GitHub CLI) oturumu. Salt-okur: yalnız `gh search` ve `gh api` GET. Yazdığı tek dosya
`orchestrator/pr-watch.json` (öğe başına son görülen yorum zamanı). Yorum metni bağlama girmez; ayrıntı için PR'ı açın.
Kendi depolarınızdaki PR'lar ve kendi yorumlarınız sayılmaz. Takipten düşen (kapanan/merge edilen) öğe bir kez bildirilir.
"""
import json
import os
import subprocess
import sys


def gh(*arg):
    p = subprocess.run(["gh", *arg], capture_output=True, timeout=30)
    if p.returncode:
        raise RuntimeError(f"gh {' '.join(arg[:2])} başarısız: {p.stderr.decode('utf-8', 'replace').strip()[:200]}")
    return p.stdout.decode("utf-8")


def durum_yolu():
    kok = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    return os.path.join(kok, "orchestrator", "pr-watch.json")


def durum_oku(yol):
    try:
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def durum_yaz(yol, durum):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".tmp", "w", encoding="utf-8") as f:  # yarım yazım eski durumu bozmasın
        json.dump(durum, f, ensure_ascii=False, indent=1)
    os.replace(yol + ".tmp", yol)


def yeniler(ogeler, son, ben):
    """Kendinizin olmayan ve son görülenden sonraki öğeler; zamanlar ISO-8601 UTC metni (gh api biçimi)."""
    return sorted((o for o in ogeler if o["u"] not in (ben, ben + "[bot]") and (not son or o["z"] > son)),
                  key=lambda o: o["z"])


def kapanis(k, d):
    """Takipten düşen öğenin satırı; d = issues API'den {s, p, m}. Hâlâ açıksa None (takipte kalır)."""
    if d["s"] == "open":
        return None
    if d.get("m"):
        return f"{k} | merge edildi ({d['m']})"
    return f"{k} | {'kapatıldı (merge yok)' if d.get('p') else 'issue kapatıldı'}"


def yorumlar(r, n, pr):
    yollar = [(f"issues/{n}/comments", "created_at")]
    if pr:
        yollar += [(f"pulls/{n}/reviews", "submitted_at"), (f"pulls/{n}/comments", "created_at")]
    out = []
    for yol, z in yollar:
        jq = f'.[] | {{u: .user.login, t: .user.type, z: .{z}, b: ((.body // "") | length), s: .state}}'
        out += [json.loads(s) for s in gh("api", f"repos/{r}/{yol}?per_page=100", "--paginate", "--jq", jq).splitlines() if s.strip()]
    # gövdesiz "COMMENTED" inceleme = satır içi yorumların kabı (çift sayılmasın); taslak incelemede zaman yok
    return [o for o in out if o["z"] and (o["b"] or o["s"] in ("APPROVED", "CHANGES_REQUESTED"))]


def calis(sessiz):
    ben = gh("api", "user", "--jq", ".login").strip()
    yol = durum_yolu()
    durum, yeni_durum, satirlar, hareket = durum_oku(yol), {}, [], 0
    hedefler = [(h["repository"]["nameWithOwner"], h["number"], tur == "prs")
                for tur in ("prs", "issues")
                for h in json.loads(gh("search", tur, "--author=@me", "--state=open", "--limit", "100", "--json", "repository,number"))
                if not h["repository"]["nameWithOwner"].lower().startswith(ben.lower() + "/")]
    for r, n, pr in hedefler:
        k = f"{r}#{n}"  # PR ve issue numaraları depoda ortak: anahtar çakışmaz
        o = yorumlar(r, n, pr)
        yeni_durum[k] = max([x["z"] for x in o] + [durum.get(k, "")])  # yorumsuz öğe de takipte: kapanınca bildirilsin
        y = yeniler(o, durum.get(k, ""), ben)
        if y:
            hareket += 1
            satirlar.append(f"{k} | {'PR' if pr else 'issue'} | yeni {len(y)} (insan {sum(x['t'] != 'Bot' for x in y)})")
        elif not sessiz:
            satirlar.append(f"{k} | yeni yok")
    for k in sorted(set(durum) - set(yeni_durum)):  # açık listeden düşenler: bir kez bildir, durumdan çıkar
        r, n = k.rsplit("#", 1)
        try:
            d = json.loads(gh("api", f"repos/{r}/issues/{n}", "--jq", "{s: .state, p: (.pull_request != null), m: .pull_request.merged_at}"))
        except RuntimeError:
            yeni_durum[k] = durum[k]  # erişilemedi: sonraki çalıştırmada yeniden denenir
            continue
        s = kapanis(k, d)
        if s:
            hareket += 1
            satirlar.append(s)
        else:
            yeni_durum[k] = durum[k]
    durum_yaz(yol, yeni_durum)
    if sessiz and not hareket:
        return [f"PR takip: {len(hedefler)} açık öğe, yeni yok"]
    return satirlar + [f"Toplam: {len(hedefler)} açık öğe, {hareket} hareket"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolu Türkçe karakterde hata vermesin
    sessiz = "--sessiz" in sys.argv[1:]
    try:
        print("\n".join(calis(sessiz)))
    except Exception as e:  # noqa: BLE001
        print(f"PR takip: uyarı, çalışmadı ({e})" if sessiz else f"HATA: {e} (durum dosyası güncellenmedi)")
        sys.exit(0 if sessiz else 1)  # hook oturum açılışını bozmasın


if __name__ == "__main__":
    main()
