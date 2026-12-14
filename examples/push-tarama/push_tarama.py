"""Push öncesi kişisel bilgi / sır taraması: izlenen dosyalar + push edilmemiş commit'ler (eklenen satır, mesaj, yazar).

Kullanım: python3 push_tarama.py [depo] [--liste yasakli.txt]
Yasaklı liste (satır başına kelime/regex, büyük/küçük harf duyarsız, `#` yorum): adınız, kullanıcı adınız, kurum adı...
Bu liste git'e girmez; şablon: yasakli.ornek.txt. Varsayılan: betiğin yanındaki yasakli.txt (yoksa yalnız yerleşik kalıplar).
İstisna satırı `!<depoya göre yol>`: o dosyada YALNIZ liste eşleşmeleri susar (e-posta/yol/token yine aranır).
Çıkış: 0 TEMİZ, 1 bulgu var, 2 kullanım/ortam hatası. Bulunan değer maskelenir (ilk 3 karakter), tam basılmaz.
"""
import argparse
import os
import re
import subprocess
import sys

KALIPLAR = {
    "e-posta": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}",
    # Users/home sonrası gerçek ad; yer tutucular (<ad>, %USERNAME%, $USER, Public...) hariç
    "kullanıcı yolu": r"(\b[A-Za-z]:[\\/]{1,2}|(?<![\w.:/~-])/([a-z]/)?)(Users|home)[\\/]{1,2}"
                      r"(?![<%$\{*.]|(Public|Default|kullanici|username|USERNAME|user|you|ad)([\\/\s\"'`]|$))[^\\/\s\"'<>:*?|`]+",
    "GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})",
    "sk- API anahtarı": r"\bsk-(proj-|ant-)?[A-Za-z0-9_-]{20,}",
    "Stripe anahtarı": r"\b[rs]k_(live|test)_[A-Za-z0-9]{16,}",
    "Slack token": r"\bxox[abposr]-[A-Za-z0-9-]{10,}",
    "AWS anahtarı": r"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "Google API anahtarı": r"\bAIza[0-9A-Za-z_-]{35}",
    "GitLab/npm/HF token": r"\b(glpat-[A-Za-z0-9_-]{20,}|npm_[A-Za-z0-9]{36}|hf_[A-Za-z0-9]{30,})",
    "özel anahtar": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "URL içinde şifre": r"\b[a-z][a-z0-9+.-]*://[^\s:/@]+:[^\s/@]+@",
    # shortcut: uzun hex/base64 yalnız anahtar adıyla atanmışsa yakalanır (lockfile hash'i yanlış pozitif olmasın); çıplak sır kaçabilir
    "anahtar ataması": r"(?i)\b(api[_-]?key|secret|token|passw(or)?d|sifre|parola)[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9+/_.=-]{20,}",
}
IZINLI_EPOSTA = re.compile(r"(?i)noreply|^git@|@(\d+x\.|example\.(com|org|net)$|.*\.(png|jpe?g|gif|svg|webp)$)")


def git(kok, *arg):
    p = subprocess.run(["git", "-C", kok, "-c", "core.quotepath=off", *arg], capture_output=True)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def kurallar_oku(liste):
    """(kurallar [(ad, regex, listeden mi)], istisna yolları küçük harf). Geçersiz regex ValueError."""
    kurallar = [(ad, re.compile(k), False) for ad, k in KALIPLAR.items()]
    istisna = set()
    if not liste:
        return kurallar, istisna
    with open(liste, encoding="utf-8-sig") as f:
        for n, s in enumerate(f, 1):
            s = s.strip()
            if not s or s.startswith("#"):
                continue
            if s.startswith("!"):
                istisna.add(s[1:].replace("\\", "/").lower())
                continue
            try:
                kurallar.append((f"yasaklı liste satır {n}", re.compile(s, re.I), True))
            except re.error:
                raise ValueError(f"liste satır {n} geçersiz regex") from None
    return kurallar, istisna


def tara(konum, metin, kurallar, istisnali, bulgular):
    for ad, rx, listeden in kurallar:
        if listeden and istisnali:
            continue
        for m in rx.finditer(metin):
            if ad == "e-posta" and IZINLI_EPOSTA.search(m.group()):
                continue
            bulgular.append(f"{konum}: {ad} ({m.group()[:3]}***)")
            break


def tara_depo(kok, kurallar, istisna):
    b = []
    # 1) İzlenen dosyalar (çalışma ağacındaki hali; ikili dosya atlanır)
    for d in filter(None, git(kok, "ls-files", "-z")[1].split("\0")):
        ist = d.lower() in istisna
        tara(f"{d} (dosya adı)", d, kurallar, ist, b)
        tam = os.path.join(kok, d)
        if not os.path.isfile(tam):
            continue
        with open(tam, "rb") as f:
            veri = f.read()
        if b"\0" in veri[:8000]:
            continue
        metin = veri.decode("utf-8", "replace")
        ilgili = [k for k in kurallar if k[1].search(metin)]  # önce tüm dosya: temiz dosyada satır döngüsü yok
        for i, s in enumerate(metin.splitlines() if ilgili else [], 1):
            tara(f"{d}:{i}", s, ilgili, ist, b)
    # 2) Push edilmemiş commit'ler: upstream varsa @{u}..HEAD, yoksa tüm geçmiş
    if git(kok, "rev-parse", "--verify", "-q", "HEAD")[0]:
        return b
    rc, ust = git(kok, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    aralik = f"{ust.strip()}..HEAD" if rc == 0 and ust.strip() else "HEAD"
    h = mod = dosya = ""
    no = 0
    for s in git(kok, "log", "-p", "--no-color", "--no-ext-diff",
                 "--format=@@@KOMIT %h%n@@@YAZAR %an <%ae> / %cn <%ce>%n%B@@@SON", aralik)[1].splitlines():
        if s.startswith("@@@KOMIT "):
            h, mod = s[9:], "mesaj"
        elif s.startswith("@@@YAZAR "):
            tara(f"commit {h} (yazar)", s[9:], kurallar, False, b)
        elif mod == "mesaj":
            if s == "@@@SON":
                mod = "diff"
            else:
                tara(f"commit {h} (mesaj)", s, kurallar, False, b)
        elif s.startswith("+++ "):
            dosya = re.sub(r"^b/", "", s[4:].rstrip("\t"))  # git boşluklu adlara sekme ekler
        elif m := re.match(r"^@@ -\d+(,\d+)? \+(\d+)", s):
            no = int(m.group(2))
        elif s.startswith("+"):
            tara(f"commit {h}:{dosya}:{no}", s[1:], kurallar, dosya.lower() in istisna, b)
            no += 1
        elif s.startswith(" "):
            no += 1
    return b


def main(argv=None):
    a = argparse.ArgumentParser(description="Push öncesi kişisel bilgi / sır taraması")
    a.add_argument("depo", nargs="?", default=".")
    a.add_argument("--liste", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "yasakli.txt"))
    o = a.parse_args(argv)
    rc, kok = git(o.depo, "rev-parse", "--show-toplevel")
    if rc or not kok.strip():
        print(f"HATA: git deposu değil: {o.depo}", file=sys.stderr)
        return 2
    try:
        kurallar, istisna = kurallar_oku(o.liste if os.path.isfile(o.liste) else None)
    except ValueError as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 2
    bulgular = tara_depo(kok.strip(), kurallar, istisna)
    if bulgular:
        print("\n".join(bulgular) + f"\nBULGU: {len(bulgular)} (push etme; düzelt ya da geçmişi temizle)")
        return 1
    print("TEMİZ")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
