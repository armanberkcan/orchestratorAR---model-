"""SubagentStop + PreToolUse(SubagentHandback) + PostToolUse(Agent) + UserPromptSubmit hook'u:
alt ajanın raporundaki iddiaları git ile karşılaştırır.

Fikir: attest (MIT), kod alınmadı. Rapor şu üç durumda alt ajana gerekçesiyle BİR KEZ geri çevrilir (SubagentStop, decision=block):
- "Değişen dosyalar"daki dosya git'te kesin değişmemiş (izleniyor, temiz, ajan başladığından beri commit yok, diskte dokunulmamış),
- raporda geçen commit depoda yok,
- ~/.claude/agents/<ajan>.md'de "Devir şablonu" geçiyor ve raporda zorunlu başlık eksik.
İkinci seferde rapor geçer; sorun sürüyorsa uyarı ana oturumun bağlamına girer: auto modda PreToolUse(SubagentHandback)
raporun sonuna ekler, diğer modlarda (handback yok) PostToolUse(Agent), arka plan ajanında UserPromptSubmit
(bitiş bildirimi) additionalContext verir. Dört olay da 2.1.358'de canlı denendi.
(SubagentStop çıktısı ana oturuma gitmez: block alt ajana, `systemMessage` yalnız kullanıcıya gider.)
"Bir kez" sayımı geçici klasördeki işaret dosyasıdır. `stop_hook_active` kullanılmaz: raporunu düz metinle bitirip
SubagentHandback'e yönlendirilen ajanın ilk gerçek teslimi de `true` gelir. İşaret yazılamazsa ret yok, döngü olmaz.
Sınır: geçici klasöre yazabilen süreç işareti önceden koyup ilk reddi atlatabilir.
Belirsiz iddia geçer: git dışı/ignore'lu dosya, başka klasörde çalışan ajanın göreli yolu ve commit'i, araç çıktısında görülmüş commit.
Değişip raporda olmayan dosya yalnız kullanıcıya uyarıdır (aynı depoda paralel ajan olabilir).
Her hata sessiz (exit 0, fail-open). Ağ yok; yalnız `git` okuma komutları çalışır, yalnız cwd ya da ~/.claude altındaki depoda
(raporda dışarıyı gösteren yol, UNC yok sayılır; git fsmonitor/hook/filter/imza programı kapalı: depo içeriği komut çalıştıramaz).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime

BASLIK = re.compile(r"^[ \t#*_>-]*De[ğg]i[şs]en dosyalar[:*\s]*", re.I | re.M)  # satır başı: düzyazıdaki ifade sayılmaz
SONRAKI = re.compile(r"\n[ \t]*(\*\*|#|(Do[ğg]rulanm|Tahmin|A[çc][ıi]k kalan|Bilinen|Test))", re.I)
# Uzantılı dosya adı/yolu; boşluk içermez (boşluklu yollar ters tırnakla yazılmalı). Türkçe ek ("a.md'deki") dışarıda kalır.
DOSYA = re.compile(r"(?:[A-Za-z]:)?[\w\-./\\]*\w\.[A-Za-z][A-Za-z0-9]{0,5}\b")
PARCA = re.compile(r"[\w\-./\\:]+")
# "commit" sözcüğünün hemen ardındaki hash listesi; başka yerdeki hash'e benzeyen metin sayılmaz.
COMMIT = re.compile(r"\bcommit\w*(?:['’]\w+)?[\s:,;`*(\[-]+((?:[0-9a-f]{7,40}(?![\w-]|\.\w)[\s,;`*)\]]*)+)", re.I)
# "commit x depoda yok", "değişiklik yok, a.py duruyor": iddia değil, düzeltmedir. Olumlu "doğrulanmış/değiştirilmiş" sayılmaz.
OLUMSUZ = re.compile(r"\byok\b|bulunam|de[ğg]il\b|do[ğg]rula(?:nma|nama|yama)|de[ğg]i[şs](?:me[dy]|tirilme[dy]|tirme[dy])|ger[çc]ekle[şs]me[dy]"
                     r"|iddia|yanl[ıi][şs]|not found|missing|unchanged|no changes?\b", re.I)
CUMLE = re.compile(r"[.;](?=\s)|\n")
# Depo kökü NUL ile değiştirildikten sonra başka klasör izi: mutlak yol, ~, .., $DEĞİŞKEN, cd <ad>, git -C <ad>
BASKA = re.compile(r"""(?:^|[\s"'=(`>])(?:[A-Za-z]:/|~|/\w|\.\./|\$\w)|\b(?:cd|pushd|chdir|Set-Location)\s+["']?(?:[\w.]|\0/\w)|\s-C\s+["']?(?:\w|\0/\w)""", re.M)
RED = "attest geri çevirdi: "
ENCOK = 5
ENFAZLA = 20000  # rapor sonu; düzenli ifadeler kötü niyetli girdide doğrusal değil
CLAUDE = os.path.join(os.path.expanduser("~"), ".claude")  # alt ajan tanımları burada (README kurulum adımı 2)
DEVIR = {"Sonuç": r"Sonu[çc]", "Değişen dosyalar": r"De[ğg]i[şs]en dosyalar", "Doğrulanmış": r"Do[ğg]rulanm[ıi][şs]",
         "Tahmin": r"Tahmin", "Açık kalan": r"A[çc][ıi]k kalan"}  # agents/*.md devir şablonu sırası
HOOK_YAZAR = "/orchestrator/audit-cost.md"  # audit_log.py aynı SubagentStop'ta yazar: ajanın değişikliği değil


def dosyalar(metin):
    """Metindeki dosya adları. Doğrusal: DOSYA her parçanın yalnız başında denenir (search/findall uzun dizide karesel)."""
    return [m.group() for p in PARCA.findall(metin) if "://" not in p for m in [DOSYA.match(p)] if m]


def transcript_oku(yol):
    """(son rapor metni, ilk kaydın zamanı, okuma dışı araç çağrılarındaki komut/yollar, araç çıktıları)."""
    rapor, bas, cagri, cikti = "", None, [], []
    with open(yol, encoding="utf-8") as f:
        for s in f:
            try:
                k = json.loads(s)
            except ValueError:  # dosya eşzamansız yazılıyor: son satır yarım olabilir
                continue
            bas = bas or k.get("timestamp")
            icerik = (k.get("message") or {}).get("content")
            for c in icerik if isinstance(icerik, list) else []:
                if c.get("type") == "tool_result":
                    cikti.append(json.dumps(c.get("content"), ensure_ascii=False))
                elif k.get("type") != "assistant":
                    continue
                elif c.get("type") == "tool_use" and c.get("name") == "SubagentHandback":
                    rapor = (c.get("input") or {}).get("message") or rapor
                elif c.get("type") == "tool_use" and c.get("name") not in ("Read", "Grep", "Glob"):  # okumak başka yerde çalışmak değil
                    g = c.get("input") or {}
                    cagri += [str(g[a]) for a in ("command", "file_path", "notebook_path", "prompt") if g.get(a)]
                elif c.get("type") == "text" and c.get("text", "").strip():
                    rapor = c["text"]
    return rapor, datetime.fromisoformat(bas.replace("Z", "+00:00")), cagri, cikti


def iddia(rapor, kesin=False):
    """Rapordaki 'Değişen dosyalar' bölümündeki dosya adları; bölüm yoksa ya da '—' ise boş küme. kesin: olumsuz satırlar atlanır."""
    m = BASLIK.search(rapor[-ENFAZLA:])
    if not m:
        return set()
    bolum = rapor[-ENFAZLA:][m.end():]
    s = SONRAKI.search(bolum)
    bolum = bolum[:s.start()] if s else bolum
    if kesin:
        bolum = "\n".join(x for x in bolum.split("\n") if not OLUMSUZ.search(x))
    adlar = set()
    for t in re.findall(r"`([^`\n]+)`", bolum):  # ters tırnak: boşluklu/Türkçe yol olduğu gibi
        if dosyalar(t) and "://" not in t:
            adlar.add(t.strip())
    for t in dosyalar(re.sub(r"`[^`\n]+`", " ", bolum)):  # URL parçası dosyalar()'da atlanır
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
    p = subprocess.run(["git", "-C", dizin, "-c", "core.quotepath=false", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=", *arg], capture_output=True, timeout=4,
                       env={**(env or os.environ), "GIT_NO_LAZY_FETCH": "1"})  # kısmi klonda eksik nesne için uzak program çalışmasın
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


def depo_koku(dizin, cwd):
    """Dizinin git kökü; cwd'nin deposu (`.git`'in durduğu üst klasör) ya da ~/.claude dışındaysa None: core.worktree dışarıyı gösterebilir."""
    k = os.path.isdir(dizin) and git(dizin, "rev-parse", "--show-toplevel")
    if not k:
        return None
    sinir = os.path.realpath(cwd)
    while not os.path.exists(os.path.join(sinir, ".git")):
        if os.path.dirname(sinir) == sinir:
            sinir = cwd
            break
        sinir = os.path.dirname(sinir)
    return k.strip() if icinde(k.strip(), sinir) else None


def degismemis(yol, bas):
    """Dosya kesin değişmemiş mi: diskte dokunulmamış, izleniyor, temiz, başlangıçtan beri commit'i yok. Git hatası = belirsiz = False."""
    if os.path.getmtime(yol) >= bas.timestamp():
        return False
    dizin, ad = os.path.split(yol)
    env = filtresiz(dizin)

    def sor(*arg):
        return git(dizin, "--literal-pathspecs", *arg, "--", ad, env=env)
    return (bool(sor("ls-files")) and sor("status", "--porcelain", "--ignore-submodules=dirty") == ""
            and sor("log", f"--since={bas.isoformat()}", "--format=%h", "--no-show-signature") == "")


def calisma_izi(metinler, cwd):
    """Komut ve yollar tek metinde, depo kökü \\0 ile değiştirilmiş (BASKA bunun üstünde aranır)."""
    kok = (git(cwd, "rev-parse", "--show-toplevel") or cwd).strip().replace("\\", "/").rstrip("/")
    kokler = [kok, re.sub(r"^([A-Za-z]):", r"/\1", kok)]  # C:/x ve Git Bash'in /c/x biçimi
    metin = "\n".join(metinler).replace("\\", "/").replace("/dev/null", "")
    return re.sub("(?:" + "|".join(map(re.escape, kokler)) + r")(?![\w.-])", "\0", metin, flags=re.I)


def olmayan_commitler(rapor, cikti, cwd):
    """Raporda 'commit <hash>' diye geçip depoda bulunmayan hash'ler; depo yoksa ya da sığ klonsa boş liste."""
    adlar = {h.lower() for c in CUMLE.split(rapor[-ENFAZLA:]) if not OLUMSUZ.search(c) for m in COMMIT.finditer(c) for h in re.findall(r"[0-9a-f]{7,40}", m.group(1), re.I)
             if not h.isdigit()}  # yalnız rakam: tarih/numara olabilir
    gorulen = "\n".join(c for c in cikti if RED not in c).lower()  # ajan hash'i bir araç çıktısında gördüyse uydurma değildir
    adlar = [h for h in sorted(adlar) if h not in gorulen][:2 * ENCOK]
    if not adlar or git(cwd, "rev-parse", "--is-shallow-repository") != "false\n":
        return []
    return [h for h in adlar if git(cwd, "rev-parse", f"--disambiguate={h}") == ""]


def karsilastir(rapor, bas, cwd, iz=""):
    """iz = calisma_izi: ajan başka yerde çalıştıysa göreli yol belirsizdir. (raporda olup değişmeyen, değişip raporda olmayan) ya da cwd git deposu değilse None."""
    adlar = {a for a in iddia(rapor) if not a.startswith("//") and icinde(a, cwd)}  # UNC: stat SMB'ye çıkar
    if not adlar:
        return None
    kokler = set()
    for d in [cwd] + [os.path.dirname(a) for a in adlar if os.path.isabs(a)]:
        k = depo_koku(d, cwd)
        if k:
            kokler.add(k)
    if not kokler:
        return None
    degisen = set().union(*(degisenler(k, bas) for k in kokler))
    baska = BASKA.search(iz)
    eksik = []
    for a in sorted(adlar & iddia(rapor, kesin=True)):
        if any(eslesir(d, a) for d in degisen):
            continue
        # Yalnız diskte bulunan yol sayılır: "Next.js" gibi dosya olmayan sözcükler ve silinen dosya sessiz geçer.
        tam = os.path.join(cwd, a)
        belirsiz = not os.path.isabs(a) and (baska or "/" + a in iz.replace("\0/" + a, ""))  # ikincisi: içteki klasörde aynı ad
        if len(eksik) < 2 * ENCOK and not belirsiz and os.path.isfile(tam) and depo_koku(os.path.dirname(tam), cwd) and degismemis(tam, bas):
            eksik.append(a)
    fazla = sorted(d for d in degisen if not any(eslesir(d, a) for a in adlar) and not d.lower().endswith(HOOK_YAZAR))
    return eksik, fazla


def liste(x):
    return ", ".join(x[:ENCOK]) + (f" (+{len(x) - ENCOK})" if len(x) > ENCOK else "")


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


def incele(ajan, rapor, bas, cagri, cikti, cwd):
    """(geri çevirme sebepleri, değişip raporda olmayan dosyalar)."""
    sorun = []
    devir = devir_eksik(ajan, rapor)
    if devir:
        sorun.append("Devir bloğu eksik: " + ", ".join(devir) + "; sıra " + " / ".join(f"**{a}**" for a in DEVIR) + ", boşsa '—'")
    iz = calisma_izi([*cagri, rapor[-ENFAZLA:]], cwd)
    eksik, fazla = karsilastir(rapor, bas, cwd, iz) or ([], [])
    if eksik:
        sorun.append("raporda var, git'te değişmemiş: " + liste(eksik))
    yok = [] if BASKA.search(iz) else olmayan_commitler(rapor, cikti, cwd)
    if yok:
        sorun.append("depoda olmayan commit: " + liste(yok))
    return sorun, fazla


def isaret(oturum, no):
    """Bu ajanın raporunun bir kez geri çevrildiğini gösteren dosya (içinde ajan türü). shortcut: silinmez, geçici klasörle temizlenir."""
    return os.path.join(tempfile.gettempdir(), "attest-" + hashlib.sha256(f"{oturum}/{no}".encode()).hexdigest()[:32])


def ilk_ret(oturum, no, ajan):
    try:
        with open(isaret(oturum, no), "x", encoding="utf-8") as f:
            f.write(ajan)
        return True
    except OSError:  # zaten var ya da yazılamıyor: geri çevirme
        return False


def ikinci_teslim(veri, olay):
    """Bir kez geri çevrilmiş rapor hâlâ sorunluysa ana oturuma giden uyarı çıktısı; yoksa None."""
    girdi, yanit = veri.get("tool_input") or {}, veri.get("tool_response") or {}
    if olay == "PreToolUse":  # SubagentHandback (auto mod): hook ajanın içinde, teslimden önce
        nolar = [veri["agent_id"]]
    elif olay == "PostToolUse":  # Agent aracı bitti: hook çağıranda. Handback'li ajan yukarıda işlendi, arka plandaki henüz bitmedi.
        nolar = [yanit["agentId"]] if yanit.get("status") == "completed" and not yanit.get("handbackReport") else []
    else:  # UserPromptSubmit: arka plan ajanının bitiş bildirimi
        nolar = re.findall(r"<task-notification>\s*<task-id>([\w-]+)</task-id>", veri.get("prompt") or "")
    uyarilar = []
    for no in nolar:
        yol = isaret(veri.get("session_id"), no)
        if not re.fullmatch(r"[\w-]+", no) or not os.path.exists(yol):
            continue  # henüz geri çevrilmedi: karar SubagentStop'ta
        with open(yol, encoding="utf-8", errors="replace") as f:
            ajan = f.read(65)
        if not re.fullmatch(r"[\w-]{1,64}", ajan):  # geçici dosyaya başkası da yazabilir: serbest metin ana oturuma girmesin
            ajan = "?"
        rapor, *kayit = transcript_oku(os.path.join(os.path.splitext(veri["transcript_path"])[0], "subagents", f"agent-{no}.jsonl"))
        sorun, _ = incele(ajan, girdi["message"] if olay == "PreToolUse" else rapor, *kayit, veri.get("cwd") or os.getcwd())
        if sorun:
            uyarilar.append(f"**attest uyarısı (hook ekledi, ajan yazmadı; {ajan} raporu bir kez geri çevrildi, sorun sürüyor):** " + "; ".join(sorun))
    if not uyarilar:
        return None
    uyari = "\n".join(uyarilar)
    ek = {"updatedInput": {**girdi, "message": girdi["message"] + "\n\n" + uyari}} if olay == "PreToolUse" else {"additionalContext": uyari}
    return {"hookSpecificOutput": {"hookEventName": olay, **ek}}


def main():
    try:
        veri = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        olay = veri.get("hook_event_name")
        if olay in ("PreToolUse", "PostToolUse", "UserPromptSubmit"):
            cevap = ikinci_teslim(veri, olay)
        else:
            ajan = (veri.get("agent_type") or "?").split(":")[-1]
            rapor, *kayit = transcript_oku(veri["agent_transcript_path"])
            sorun, fazla = incele(ajan, rapor, *kayit, veri.get("cwd") or os.getcwd())
            if sorun and ilk_ret(veri.get("session_id"), veri.get("agent_id"), ajan):
                cevap = {"decision": "block", "reason": RED + "; ".join(sorun) + ". İddiayı kontrol et, düzeltilmiş raporun tamamını yeniden ver."}
            else:
                if fazla:
                    sorun.append("git'te değişmiş, raporda yok: " + liste(fazla))
                cevap = {"systemMessage": f"attest ({ajan}): " + "; ".join(sorun)} if sorun else None
        if cevap:
            sys.stdout.buffer.write(json.dumps(cevap, ensure_ascii=False).encode("utf-8"))
    except Exception:
        pass  # fail-open: hook oturumu asla bozmaz
    sys.exit(0)


if __name__ == "__main__":
    main()
