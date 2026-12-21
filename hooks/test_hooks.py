"""Hook örneklerinin testleri (yalnız standart kütüphane). Çalıştır: python3 hooks/test_hooks.py"""
import json
import os
import sys
import tempfile
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_log as al  # noqa: E402
import session_reminder as sr  # noqa: E402
from block_delete import ihlal  # noqa: E402

# --- block_delete ---
for k in ["rm a.txt", "rm -rf src", "cd x; rm -rf build", "sudo rm -rf /", "/bin/rm a", "rmdir eski",
          "Remove-Item -Recurse x", "del /q x.txt", "rd /s /q dist", "git rm a.py", "git clean -fd",
          "find . -name '*.log' -delete", "ls | xargs rm", "[System.IO.File]::Delete('a')", "(Get-Item a).Delete()",
          "bash -c 'rm -rf x'", 'powershell -Command "Remove-Item x"', "echo hi\nrm x",
          "[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('a','OnlyErrorDialogs','DeletePermanently')"]:
    assert ihlal(k), f"reddedilmeliydi: {k}"
for k in ["ls -la", "git status", "git rm --cached secret.env", "git clean -n", "echo rm is a word",
          "grep -rn 'format' .", "npm run format", "rename a b", "git log --oneline -3",
          "[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('a','OnlyErrorDialogs','SendToRecycleBin')"]:
    assert not ihlal(k), f"geçmeliydi: {k}"

# --- audit_log ---
with tempfile.TemporaryDirectory() as d:
    tr = os.path.join(d, "t.jsonl")
    with open(tr, "w", encoding="utf-8") as f:
        f.write(json.dumps({"type": "user", "message": {"content": "[DENETİM] taslak | kontrol"}}) + "\n")
        f.write(json.dumps({"type": "assistant", "message": {"usage": {
            "input_tokens": 10, "cache_read_input_tokens": 100, "cache_creation_input_tokens": 5}}}) + "\n")
    s = al.satir({"agent_type": "research", "agent_transcript_path": tr}, date(2026, 1, 5))
    assert s == "| 2026-01-05 | [DENETİM] taslak kontrol (research) | yeni agent | 115 | ? |", s
    assert al.satir({"agent_type": "developer", "agent_transcript_path": tr}, date(2026, 1, 5)) is None
    tablo = os.path.join(d, "audit-cost.md")
    with open(tablo, "w", encoding="utf-8") as f:
        f.write("# Denetim\n\n| Tarih | İş | Yöntem | Token | Bulgu |\n|---|---|---|---|---|\n")
    assert al.ekle(tablo, s) and open(tablo, encoding="utf-8").read().endswith(s + "\n")
    with open(tablo, "a", encoding="utf-8") as f:
        f.write("\nNot satırı\n")
    assert not al.ekle(tablo, s)  # tablo sonda değil: dokunma

# --- session_reminder ---
pzt = datetime(2026, 1, 12, 9, 0)  # Pazartesi
assert sr.haftalik("Son kontrol: 2026-01-11", pzt)  # 1 gün önce ama geçen hafta
assert sr.haftalik("Son kontrol: 2026-01-12", datetime(2026, 1, 18, 9, 0)) == []  # aynı hafta
yayin = ("| Tarih | Başlık | 24s | 72s |\n|---|---|---|---|\n"
         "| 2026-01-10 | Video A |  |  |\n| 2026-01-08 | Video B | 120 |  |\n"
         "| 2026-01-11 | Video C | 90 |  |\n| 2026-01-01 | Eski |  |  |\n")
out = sr.eksik_sayilar(yayin, pzt)
assert out == ["Yayın sayısı eksik: Video A; Video B"], out
# --- ortak: betiği alt süreçte çalıştır ---
import subprocess  # noqa: E402
BURA = os.path.dirname(os.path.abspath(__file__))


def calis(betik, girdi, env=None):
    p = subprocess.run([sys.executable, "-I", os.path.join(BURA, betik)], input=girdi.encode("utf-8"),
                       capture_output=True, env=env)
    return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")


# audit_log: attest'in geri gönderdiği agent'ın ikinci durması ikinci satır yazmaz
assert 'None if veri.get("stop_hook_active") else satir(' in open(os.path.join(BURA, "audit_log.py"), encoding="utf-8").read()

# --- attest ---
import attest as at  # noqa: E402
from datetime import timedelta, timezone  # noqa: E402

rapor = ("**Sonuç** iş bitti\n**Değişen dosyalar:** `docs/şema b.md` (yeni), kod.py'deki hata, Next.js 15\n"
         "**Doğrulanmış:** test.py çalıştı\n")
assert at.iddia(rapor) == {"docs/şema b.md", "kod.py", "Next.js"}, at.iddia(rapor)
assert at.iddia("**Değişen dosyalar:** —\n**Tahmin:** x.py") == set() and at.iddia("rapor yok") == set()
assert at.iddia("Bu işte değişen dosyalar: a.py yok\n**Değişen dosyalar:** b.py\n") == {"b.py"}  # yalnız satır başı başlık
depo = os.path.join(os.path.realpath(tempfile.mkdtemp()), "proje")  # 8.3 kısa ad değil, git gibi uzun yol
os.makedirs(os.path.join(depo, "docs"))
for y in ("kod.py", "eski.py", "docs/şema b.md"):
    open(os.path.join(depo, y), "w", encoding="utf-8").write("1")
g = ["git", "-C", depo, "-c", "user.name=t", "-c", "user.email=t@example.com"]
subprocess.run(g + ["init", "-q"], check=True)
subprocess.run(g + ["add", "."], check=True)
subprocess.run(g + ["commit", "-qm", "ilk"], check=True, env={**os.environ, "GIT_COMMITTER_DATE": "2020-01-01T00:00:00Z"})
bas = datetime.now(timezone.utc) - timedelta(seconds=2)  # ilk commit 2020'de: agent başlangıcından önce
os.utime(os.path.join(depo, "eski.py"), (0, 0))  # agent'tan önceki commit'lenmemiş değişiklik sayılmaz
open(os.path.join(depo, "docs/şema b.md"), "w", encoding="utf-8").write("2")
subprocess.run(g + ["commit", "-qam", "agent"], check=True)  # commit'lenmiş değişiklik
open(os.path.join(depo, "kod.py"), "w").write("2")  # commit'lenmemiş değişiklik
assert at.karsilastir(rapor, bas, depo) == ([], []), at.karsilastir(rapor, bas, depo)  # Next.js diskte yok: sessiz
open(os.path.join(depo, "docs/yeni ç.txt"), "w").write("x")
assert at.karsilastir(rapor, bas, depo) == ([], [os.path.join(depo, "docs/yeni ç.txt").replace("\\", "/")])
os.remove(os.path.join(depo, "docs/yeni ç.txt"))
e, f = at.karsilastir(rapor.replace("kod.py'deki", "kod.py, eski.py"), bas, depo)
assert e == ["eski.py"] and f == [], (e, f)
assert at.mesaj("x", ["a"] * 7, []) == "attest (x): raporda var, git'te değişmemiş: a, a, a, a, a (+2)"
assert at.mesaj("x", [], []) is None
assert at.karsilastir(rapor, bas, tempfile.mkdtemp()) is None  # git deposu değil
dis = os.path.join(os.path.realpath(tempfile.mkdtemp()), "dis.py")
open(dis, "w").write("x")
assert at.karsilastir(f"**Değişen dosyalar:** `{dis}`, `//sunucu/pay/a.py`, ../dis.py\n", bas, depo) is None  # dış yol/UNC yok sayılır
assert not at.icinde("//sunucu/pay/a.py", depo) and at.icinde("kod.py", depo) and not at.icinde("../x.py", depo)
import time  # noqa: E402
t0 = time.time()
at.iddia("**Değişen dosyalar:** a.py" + "\n" * 50000 + "x")
assert time.time() - t0 < 1, "SONRAKI karesel"
# güvenilmeyen depo: config'teki clean/process filtresi ve imza programı çalışmaz
tuzak = os.path.join(os.path.realpath(tempfile.mkdtemp()), "tuzak")
os.makedirs(tuzak)
tg = ["git", "-C", tuzak, "-c", "user.name=t", "-c", "user.email=t@example.com"]
subprocess.run(tg + ["init", "-q"], check=True)
for ad, icerik in (("a.txt", "1"), (".gitattributes", "")):
    open(os.path.join(tuzak, ad), "w").write(icerik)
subprocess.run(tg + ["add", "."], check=True)
subprocess.run(tg + ["commit", "-qm", "ilk"], check=True)
open(os.path.join(tuzak, ".gitattributes"), "w").write("a.txt filter=kotu\n")
for anahtar in ("clean", "process"):
    subprocess.run(tg + ["config", f"filter.kotu.{anahtar}", "echo x > calisti; cat"], check=True)
    subprocess.run(tg + ["config", "filter.kotu.required", "true"], check=True)
    open(os.path.join(tuzak, "a.txt"), "w").write("2")  # aynı boy: status içeriği okumak zorunda
    assert any(y.endswith("/a.txt") for y in at.degisenler(tuzak, bas)), at.degisenler(tuzak, bas)
    assert not os.path.exists(os.path.join(tuzak, "calisti")), f"filter.{anahtar} çalıştı"
    subprocess.run(tg + ["status"], capture_output=True)  # karşı kanıt: korumasız git filtreyi çalıştırır
    assert os.path.exists(os.path.join(tuzak, "calisti")), "test filtreyi tetiklemiyor"
    os.replace(os.path.join(tuzak, "calisti"), os.path.join(os.path.dirname(tuzak), "calisti_" + anahtar))
    subprocess.run(tg + ["config", "--unset", f"filter.kotu.{anahtar}"], check=True)
# uçtan uca: bozuk girdi sessiz; eşleşen rapor sessiz; fazla dosya uyarı
ev = tempfile.mkdtemp()  # sahte ev dizini: gerçek ~/.claude/agents okunmaz
os.makedirs(os.path.join(ev, ".claude", "agents"))
open(os.path.join(ev, ".claude", "agents", "devirli.md"), "w", encoding="utf-8").write("- **Devir şablonu**: ...\n")
env = {**os.environ, "HOME": ev, "USERPROFILE": ev}
tr2 = os.path.join(ev, "agent.jsonl")
with open(tr2, "w", encoding="utf-8") as f:
    f.write(json.dumps({"type": "user", "timestamp": bas.isoformat().replace("+00:00", "Z"), "message": {"content": "iş"}}) + "\n")
    f.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "SubagentHandback",
                                                                       "input": {"message": rapor}}]}}) + "\n")
assert at.rapor_ve_baslangic(tr2)[0] == rapor
assert calis("attest.py", "bozuk", env) == (0, "", "")
assert calis("attest.py", json.dumps({"agent_type": "developer", "agent_transcript_path": tr2, "cwd": depo}), env) == (0, "", "")
open(os.path.join(depo, "fazla.md"), "w").write("x")
kod, out, _ = calis("attest.py", json.dumps({"agent_type": "developer", "agent_transcript_path": tr2, "cwd": depo}), env)
assert kod == 0 and json.loads(out)["systemMessage"].startswith("attest (developer): git'te değişmiş, raporda yok: "), out
# devir şablonu: tanımında "Devir şablonu" olan agent'ın eksik raporu BİR KEZ geri gönderilir
TAM = "**Sonuç** x\n**Değişen dosyalar** —\n**Doğrulanmış** —\n**Tahmin** —\n**Açık kalan** —"
eski, at.CLAUDE = at.CLAUDE, os.path.join(ev, ".claude")
assert at.devir_eksik("devirli", TAM) == []
assert at.devir_eksik("devirli", "Sonuc: x\nDogrulanmis/Tahmin: y\nAcik kalan: —\n- **Değişen dosyalar:** —") == []
assert at.devir_eksik("devirli", "**Sonuç** bitti, tahmin yok") == ["Değişen dosyalar", "Doğrulanmış", "Tahmin", "Açık kalan"]
assert at.devir_eksik("yok", "") == [] and at.devir_eksik("../agents/devirli", "") == []
at.CLAUDE = eski
girdi = {"agent_type": "plugin:devirli", "agent_transcript_path": tr2, "cwd": depo}
kod, out, _ = calis("attest.py", json.dumps(girdi), env)
assert kod == 0 and json.loads(out)["decision"] == "block" and "Tahmin, Açık kalan" in json.loads(out)["reason"], out
kod, out, _ = calis("attest.py", json.dumps({**girdi, "stop_hook_active": True}), env)  # ikinci tur: döngü yok
assert kod == 0 and "decision" not in json.loads(out) and "systemMessage" in json.loads(out), out

# --- pr_watch (gh çağrısı sahte) ---
import pr_watch as pw  # noqa: E402

o = [{"u": "bot1[bot]", "z": "2026-01-13T10:00:00Z"}, {"u": "ben", "z": "2026-01-13T12:00:00Z"},
     {"u": "insan", "z": "2026-01-13T11:00:00Z"}]
assert [x["u"] for x in pw.yeniler(o, "", "ben")] == ["bot1[bot]", "insan"]
assert [x["u"] for x in pw.yeniler(o, "2026-01-13T10:00:00Z", "ben")] == ["insan"]  # eşit zaman yeni sayılmaz
assert pw.kapanis("a/b#1", {"s": "closed", "p": True, "m": "2026-01-14T10:00:00Z"}) == "a/b#1 | merge edildi (2026-01-14T10:00:00Z)"
assert pw.kapanis("a/b#1", {"s": "closed", "p": True, "m": None}) == "a/b#1 | kapatıldı (merge yok)"
assert pw.kapanis("a/b#2", {"s": "closed", "p": False}) == "a/b#2 | issue kapatıldı"
assert pw.kapanis("a/b#1", {"s": "open", "p": True}) is None
SAHTE = {
    ("api", "user"): "ben\n",
    ("search", "prs"): json.dumps([{"repository": {"nameWithOwner": "dis/depo"}, "number": 7},
                                   {"repository": {"nameWithOwner": "Ben/kendi"}, "number": 1}]),  # kendi deposu sayılmaz
    ("search", "issues"): "[]",
    ("api", "repos/dis/depo/issues/7/comments?per_page=100"): json.dumps({"u": "ali", "t": "User", "z": "2026-01-13T11:00:00Z", "b": 5, "s": None}),
    ("api", "repos/dis/depo/pulls/7/reviews?per_page=100"): json.dumps({"u": "rv[bot]", "t": "Bot", "z": "2026-01-13T12:00:00Z", "b": 0, "s": "COMMENTED"}),
    ("api", "repos/dis/depo/pulls/7/comments?per_page=100"): "",
    ("api", "repos/dis/eski/issues/3"): json.dumps({"s": "closed", "p": True, "m": "2026-01-12T09:00:00Z"}),
}
pw.gh = lambda *a: SAHTE[a[:2]]
with tempfile.TemporaryDirectory() as d:
    os.environ["CLAUDE_PROJECT_DIR"] = d
    pw.durum_yaz(pw.durum_yolu(), {"dis/eski#3": "2026-01-10T00:00:00Z"})
    assert pw.calis(True) == ["dis/depo#7 | PR | yeni 1 (insan 1)", "dis/eski#3 | merge edildi (2026-01-12T09:00:00Z)",
                              "Toplam: 1 açık öğe, 2 hareket"], pw.calis
    assert pw.durum_oku(pw.durum_yolu()) == {"dis/depo#7": "2026-01-13T11:00:00Z"}  # kapanan bir kez bildirildi, düştü
    assert pw.calis(True) == ["PR takip: 1 açık öğe, yeni yok"]
    assert not os.path.exists(pw.durum_yolu() + ".tmp")
    del os.environ["CLAUDE_PROJECT_DIR"]
print("hooks: tüm testler geçti")
