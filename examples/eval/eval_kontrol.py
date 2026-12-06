"""Mini eval: ajan çıktılarını gorevler.json ölçütleriyle kontrol eder (yalnız standart kütüphane).

Kullanım: python3 examples/eval/eval_kontrol.py <cikti.md> [gorevler.json]
Çıktı dosyasında her görevin cevabı '=== gorev: <id> ===' satırıyla başlar.
Çıkış kodu: 0 hepsi GEÇTİ, 1 en az bir KALDI, 2 kullanım hatası.
"""
import json
import os
import re
import sys

BASLIK = re.compile(r"^=== gorev: (\S+) ===\s*$", re.M)


def bolumler(metin):
    """Çıktıyı {görev_id: cevap} sözlüğüne ayırır."""
    parcalar = BASLIK.split(metin)
    return {parcalar[i]: parcalar[i + 1].strip() for i in range(1, len(parcalar), 2)}


def olcut_gecti(olcut, cevap):
    if "var" in olcut:
        return re.search(olcut["var"], cevap) is not None
    if "yok" in olcut:
        return re.search(olcut["yok"], cevap) is None
    if "en_fazla_kelime" in olcut:
        return len(cevap.split()) <= olcut["en_fazla_kelime"]
    if "en_fazla_satir" in olcut:
        return len([s for s in cevap.splitlines() if s.strip()]) <= olcut["en_fazla_satir"]
    raise ValueError(f"bilinmeyen ölçüt: {olcut}")


def degerlendir(gorevler, metin):
    """[(id, geçti_mi, [kalan ölçüt adları])] döner. Cevabı olmayan görev KALDI sayılır."""
    cevaplar = bolumler(metin)
    sonuc = []
    for g in gorevler:
        cevap = cevaplar.get(g["id"])
        if not cevap:
            sonuc.append((g["id"], False, ["cevap yok"]))
            continue
        kalan = [o["ad"] for o in g["olcutler"] if not olcut_gecti(o, cevap)]
        esik = g.get("esik", len(g["olcutler"]))
        sonuc.append((g["id"], len(g["olcutler"]) - len(kalan) >= esik, kalan))
    return sonuc


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    gorev_yolu = argv[2] if len(argv) == 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "gorevler.json")
    try:
        with open(gorev_yolu, encoding="utf-8") as f:
            gorevler = json.load(f)["gorevler"]
        with open(argv[1], encoding="utf-8") as f:
            metin = f.read()
    except (OSError, ValueError, KeyError) as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 2
    sonuc = degerlendir(gorevler, metin)
    for gid, gecti, kalan in sonuc:
        print(f"{'GEÇTİ' if gecti else 'KALDI'}  {gid}" + (f"  (kalan: {', '.join(kalan)})" if kalan else ""))
    gecen = sum(1 for _, g, _ in sonuc if g)
    print(f"Toplam: {gecen}/{len(sonuc)} GEÇTİ")
    return 0 if gecen == len(sonuc) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolunda Türkçe karakter
    sys.exit(main(sys.argv))
