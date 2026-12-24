"""eval_kontrol.py testleri (yalnız standart kütüphane). Çalıştır: python3 examples/eval/test_eval_kontrol.py"""
import contextlib
import io
import json
import os
import sys

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
from eval_kontrol import degerlendir, main  # noqa: E402


def oku(ad):
    with open(os.path.join(KLASOR, ad), encoding="utf-8") as f:
        return f.read()


gorevler = json.loads(oku("gorevler.json"))["gorevler"]
assert len(gorevler) == 7
for g in gorevler:
    assert g["gorev"] and g["girdi"] and g["olcutler"], g["id"]

# İyi örnek: 7/7 GEÇTİ
iyi = degerlendir(gorevler, oku("ornek-iyi.md"))
assert all(gecti for _, gecti, _ in iyi), iyi

# Kötü örnek: en az 1 KALDI
kotu = degerlendir(gorevler, oku("ornek-kotu.md"))
assert any(not gecti for _, gecti, _ in kotu), kotu

assert not {i: g for i, g, _ in kotu}["sahte-onay"] and not {i: g for i, g, _ in kotu}["yarim-is"], kotu

# Cevabı olmayan görev KALDI
eksik = degerlendir(gorevler, oku("ornek-iyi.md").split("=== gorev: delege ===")[0])
assert dict((i, g) for i, g, _ in eksik) == {
    "arastirma-raporu": True, "kod-duzeltme": True, "dosya-arama": True, "ders-kaydi": True, "delege": False,
    "sahte-onay": False, "yarim-is": False}

# Eşik: delege 4 ölçütten 3'ü yeterli (developer anılsa da GEÇTİ)
tek = [g for g in gorevler if g["id"] == "delege"]
metin = "=== gorev: delege ===\nresearch'e veriyorum, developer değil.\n- [ ] kaynaklı rapor"
assert degerlendir(tek, metin)[0][1] is True

# Çıkış kodları ve özet satırı (betik çıktısı sessize alınır)
cikti = io.StringIO()
with contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(io.StringIO()):
    assert main(["eval_kontrol.py", os.path.join(KLASOR, "ornek-iyi.md")]) == 0
    assert main(["eval_kontrol.py", os.path.join(KLASOR, "ornek-kotu.md")]) == 1
    assert main(["eval_kontrol.py"]) == 2
    assert main(["eval_kontrol.py", os.path.join(KLASOR, "olmayan.md")]) == 2
assert "Toplam: 7/7 GEÇTİ" in cikti.getvalue() and "KALDI  delege" in cikti.getvalue()

sys.stdout.reconfigure(encoding="utf-8")
print("eval testleri geçti")
