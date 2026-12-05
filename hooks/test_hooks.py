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
print("hooks: tüm testler geçti")
