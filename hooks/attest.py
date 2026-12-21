"""SubagentStop hook: alt ajanın raporundaki "Değişen dosyalar" iddiasını git değişiklikleriyle karşılaştırır.

Fikir: attest (MIT) — kod alınmadı. Dosya karşılaştırması yalnız uyarır, engellemez. Uyarı `systemMessage` olarak kullanıcıya görünür:
Claude Code'da SubagentStop çıktısı ana modele gitmez (exit 0 = gösterilmez, exit 2 ve additionalContext = alt ajana
gider ve onu sürdürür); `systemMessage` kullanıcıya uyarı olarak görünür.
Girdi: agent_type, agent_transcript_path, cwd. Rapor = transcript'teki son SubagentHandback mesajı, yoksa son assistant metni.
Her hata sessiz (exit 0). Ağ yok; yalnız `git` okuma komutları çalışır, yalnız cwd ya da ~/.claude altındaki depoda
(raporda dışarıyı gösteren yol, UNC yok sayılır; git fsmonitor/hook/filter/imza programı kapalı: depo içeriği komut çalıştıramaz).
Devir bloğu: ~/.claude/agents/<ajan>.md'de "Devir şablonu" geçiyorsa ve raporda zorunlu başlık eksikse alt ajan BİR KEZ geri gönderilir
(decision=block); stop_hook_active doluysa (ikinci tur) yalnız dosya karşılaştırması yapılır, döngü olmaz.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime

BASLIK = re.compile(r"^[ \t#*_>-]*De[ğg]i[şs]en dosyalar[:*\s]*", re.I | re.M)  # satır başı: düzyazıdaki ifade sayılmaz
SONRAKI = re.compile(r"\n[ \t]*(\*\*|#|(Do[ğg]rulanm|Tahmin|A[çc][ıi]k kalan|Bilinen|Test))", re.I)
# Uzantılı dosya adı/yolu; boşluk içermez (boşluklu yollar ters tırnakla yazılmalı). Türkçe ek ("a.md'deki") dışarıda kalır.
DOSYA = re.compile(r"(?:[A-Za-z]:)?[\w\-./\\]*\w\.[A-Za-z][A-Za-z0-9]{0,5}\b")
ENCOK = 5
ENFAZLA = 20000  # rapor sonu; düzenli ifadeler kötü niyetli girdide doğrusal değil
CLAUDE = os.path.join(os.path.expanduser("~"), ".claude")  # alt ajan tanımları burada (README kurulum adımı 2)
DEVIR = {"Sonuç": r"Sonu[çc]", "Değişen dosyalar": r"De[ğg]i[şs]en dosyalar", "Doğrulanmış": r"Do[ğg]rulanm[ıi][şs]",
         "Tahmin": r"Tahmin", "Açık kalan": r"A[çc][ıi]k kalan"}  # agents/*.md devir şablonu sırası
HOOK_YAZAR = "/orchestrator/audit-cost.md"  # audit_log.py aynı SubagentStop'ta yazar: ajanın değişikliği değil


def rapor_ve_baslangic(yol):
    """(son rapor metni, ilk kaydın zamanı)."""
    rapor, bas = "", None
    with open(yol, encoding="utf-8") as f:
        for s in f:
            k = json.loads(s)
            bas = bas or k.get("timestamp")
            if k.get("type") != "assistant":
                continue
            for c in (k.get("message") or {}).get("content") or []:
                if c.get("type") == "tool_use" and c.get("name") == "SubagentHandback":
                    rapor = (c.get("input") or {}).get("message") or rapor
                elif c.get("type") == "text" and c.get("text", "").strip():
                    rapor = c["text"]
    return rapor, datetime.fromisoformat(bas.replace("Z", "+00:00"))


def iddia(rapor):
    """Rapordaki 'Değişen dosyalar' bölümündeki dosya adları; bölüm yoksa ya da '—' ise boş küme."""
    m = BASLIK.search(rapor[-ENFAZLA:])
    if not m:
        return set()
    bolum = rapor[-ENFAZLA:][m.end():]
    s = SONRAKI.search(bolum)
    bolum = bolum[:s.start()] if s else bolum
    adlar = set()
    for t in re.findall(r"`([^`\n]+)`", bolum):  # ters tırnak: boşluklu/Türkçe yol olduğu gibi
        if DOSYA.search(t) and "://" not in t:
            adlar.add(t.strip())
    for t in DOSYA.findall(re.sub(r"`[^`\n]+`|\S+://\S+", " ", bolum)):
        adlar.add(t)
    return {a.replace("\\", "/").rstrip("/.") for a in adlar}


def filtresiz(kok):
    """Depo config'indeki filter sürücülerini boşaltan ortam: `git status` onları çalıştırıp depo içeriğine komut yürütmesin."""
    adlar = {a.rsplit(".", 1)[0] for a in (git(kok, "config", "-z", "--name-only", "--get-regexp", r"^filter\.") or "").split("\0") if a}
    cift = [(f"{a}.{k}", v) for a in sorted(adlar) for k, v in (("clean", ""), ("process", ""), ("required", "false"))]
    env = {**os.environ, "GIT_CONFIG_COUNT": str(len(cift))}  # -c değil: filter adında "=" olabilir
    for i, (k, v) in enumerate(cift):
        env[f"GIT_CONFIG_KEY_{i}"], env[f"GIT_CONFIG_VALUE_{i}"] = k, v
    return env


def git(dizin, *arg, env=None):
    p = subprocess.run(["git", "-C", dizin, "-c", "core.quotepath=false", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=", *arg], capture_output=True, timeout=4, env=env)
    return p.stdout.decode("utf-8", "replace") if p.returncode == 0 else None


def degisenler(kok, bas):
    """Depoda ajanın başlangıcından beri değişen dosyaların mutlak yolları (/ ile)."""
    # shortcut: commit'ler zamana göre (--since); aynı depoda paralel çalışan ajanın commit'i de sayılır. Gerekirse SubagentStart'ta HEAD kaydet.
    yollar = set(filter(None, (git(kok, "log", f"--since={bas.isoformat()}", "--name-only", "--format=", "-z", "--no-show-signature") or "").split("\0")))
    durum = (git(kok, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignore-submodules=dirty", env=filtresiz(kok)) or "").split("\0")
    i = 0
    while i < len(durum):
        e = durum[i]
        if len(e) > 3:
            yol = e[3:]
            tam = os.path.join(kok, yol)
            # shortcut: commit'lenmemiş değişiklik mtime >= başlangıç ise ajanın sayılır; silinen dosya (mtime yok) atlanır.
            if os.path.exists(tam) and os.path.getmtime(tam) >= bas.timestamp():
                yollar.add(yol)
        i += 2 if e[:1] in ("R", "C") else 1  # -z'de yeniden adlandırmanın eski yolu ayrı alanda
    return {os.path.join(kok, y).replace("\\", "/") for y in yollar}


def eslesir(tam, ad):
    tam, ad = tam.lower(), ad.lower().lstrip("./")
    return tam == ad or tam.endswith("/" + ad)


def icinde(yol, cwd):
    """Yol cwd ya da ~/.claude altında mı: önce sözcüksel, sonra symlink çözülerek (dış yola stat/git yok)."""
    def alt(p, kok):
        kok = os.path.normcase(os.path.realpath(kok))
        try:
            return os.path.commonpath((kok, os.path.normcase(p))) == kok
        except ValueError:  # başka sürücü / UNC
            return False
    p = os.path.normpath(os.path.join(os.path.realpath(cwd), yol))
    return any(alt(p, k) and alt(os.path.realpath(p), k) for k in (cwd, CLAUDE))


def karsilastir(rapor, bas, cwd):
    """(raporda olup değişmeyen, değişip raporda olmayan) ya da cwd git deposu değilse None."""
    adlar = {a for a in iddia(rapor) if not a.startswith("//") and icinde(a, cwd)}  # UNC: stat SMB'ye çıkar
    if not adlar:
        return None
    kokler = set()
    for d in [cwd] + [os.path.dirname(a) for a in adlar if os.path.isabs(a)]:
        k = os.path.isdir(d) and git(d, "rev-parse", "--show-toplevel")
        if k:
            kokler.add(k.strip())
    if not kokler:
        return None
    degisen = set().union(*(degisenler(k, bas) for k in kokler))
    eksik = []
    for a in sorted(adlar):
        if any(eslesir(d, a) for d in degisen):
            continue
        # shortcut: yalnız diskte bulunan yol uyarılır ("Next.js" gibi dosya olmayan sözcükler sessiz geçer); gitignore'lu dosya yanlış alarm verir.
        if os.path.isfile(a if os.path.isabs(a) else os.path.join(cwd, a)):
            eksik.append(a)
    fazla = sorted(d for d in degisen if not any(eslesir(d, a) for a in adlar) and not d.lower().endswith(HOOK_YAZAR))
    return eksik, fazla


def mesaj(ajan, eksik, fazla):
    def liste(x):
        return ", ".join(x[:ENCOK]) + (f" (+{len(x) - ENCOK})" if len(x) > ENCOK else "")
    p = []
    if eksik:
        p.append("raporda var, git'te değişmemiş: " + liste(eksik))
    if fazla:
        p.append("git'te değişmiş, raporda yok: " + liste(fazla))
    return f"attest ({ajan}): " + "; ".join(p) if p else None


def devir_eksik(ajan, rapor):
    """Ajan tanımında 'Devir şablonu' varsa rapordaki eksik zorunlu başlıklar; yoksa boş liste."""
    if not re.fullmatch(r"[\w-]+", ajan):
        return []
    try:
        with open(os.path.join(CLAUDE, "agents", ajan + ".md"), encoding="utf-8") as f:
            if "Devir şablonu" not in f.read():
                return []
    except OSError:
        return []
    rapor = rapor[-ENFAZLA:]
    # Başlık: satır başında, **kalın** ya da "/" sonrası ("Doğrulanmış/Tahmin" tek satır biçimi).
    return [ad for ad, d in DEVIR.items() if not re.search(rf"(?:^[ \t#*_>-]*|\*\*|/[ \t]*){d}", rapor, re.I | re.M)]


def main():
    try:
        veri = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        rapor, bas = rapor_ve_baslangic(veri["agent_transcript_path"])
        ajan = (veri.get("agent_type") or "?").split(":")[-1]
        eksik = [] if veri.get("stop_hook_active") else devir_eksik(ajan, rapor)
        if eksik:
            neden = ("Devir bloğu eksik: " + ", ".join(eksik) + ". Raporu bu sırayla, boşsa '—' yazarak yeniden ver: "
                     + " / ".join(f"**{a}**" for a in DEVIR) + ".")
            sys.stdout.buffer.write(json.dumps({"decision": "block", "reason": neden}, ensure_ascii=False).encode("utf-8"))
            sys.exit(0)
        sonuc = karsilastir(rapor, bas, veri.get("cwd") or os.getcwd())
        m = sonuc and mesaj(ajan, *sonuc)
        if m:
            sys.stdout.buffer.write(json.dumps({"systemMessage": m}, ensure_ascii=False).encode("utf-8"))
    except Exception:
        pass  # fail-open: hook oturumu asla bozmaz
    sys.exit(0)


if __name__ == "__main__":
    main()
