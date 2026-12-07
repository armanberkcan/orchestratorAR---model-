"""teslim_kontrol.py testleri (yalnız standart kütüphane). Çalıştır: python3 examples/teslim-dogrulama/test_teslim_kontrol.py"""
import contextlib
import io
import os
import sys
import tempfile
from unittest import mock

sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolunda Türkçe karakter
KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
import teslim_kontrol  # noqa: E402
from teslim_kontrol import kontrol, main  # noqa: E402

GECEN = os.path.join(KLASOR, "aday-gecen.md")
KALAN = os.path.join(KLASOR, "aday-kalan.md")
ESKI = "## Özet\neski sürüm\nhttps://example.com/eski\n"


def oku(yol):
    with open(yol, encoding="utf-8", newline="") as f:
        return f.read()


def calistir(*arg):
    with contextlib.redirect_stdout(io.StringIO()) as o, contextlib.redirect_stderr(io.StringIO()):
        kod = main(["teslim_kontrol.py", *arg])
    return kod, o.getvalue()


# Kontrol mantığı
assert kontrol(oku(GECEN)) == []
assert len(kontrol(oku(KALAN))) == 2  # boş özet + link yok
assert kontrol("## Özet\r\nmetin https://a.b\r\n") == []  # CRLF
assert kontrol("## Özet\n## Ayrıntı\nhttps://a.b") == ["'## Özet' bölümü yok ya da boş"]
assert kontrol("## Özetler\nmetin https://a.b") != []  # başka başlık sayılmaz
assert kontrol("## Özet\nmetin, link yok") == ["kaynak linki (http/https) yok"]

with tempfile.TemporaryDirectory() as d:
    hedef = os.path.join(d, "rapor.md")

    # Geçen aday: hedef yoksa oluşur, varsa değişir; geçici dosya kalmaz
    assert calistir(GECEN, hedef)[0] == 0 and oku(hedef) == oku(GECEN)
    with open(hedef, "w", encoding="utf-8", newline="") as f:
        f.write(ESKI)
    assert calistir(GECEN, hedef)[0] == 0 and oku(hedef) == oku(GECEN)

    # Kalan aday: eski sürüm aynen kalır, neden yazılır
    with open(hedef, "w", encoding="utf-8", newline="") as f:
        f.write(ESKI)
    kod, cikti = calistir(KALAN, hedef)
    assert kod == 1 and oku(hedef) == ESKI
    assert "REDDEDİLDİ" in cikti and "kaynak linki" in cikti

    # Yazma yarıda hata verirse: hedef eski, geçici dosya silinmiş
    with mock.patch.object(teslim_kontrol.os, "replace", side_effect=OSError("disk dolu")):
        assert calistir(GECEN, hedef)[0] == 2
    assert oku(hedef) == ESKI
    assert os.listdir(d) == ["rapor.md"], os.listdir(d)

    # Symlink hedef: bağlantı kalır, gerçek dosya güncellenir (izin yoksa atlanır)
    gercek, baglanti = os.path.join(d, "gercek.md"), os.path.join(d, "baglanti.md")
    with open(gercek, "w", encoding="utf-8", newline="") as f:
        f.write(ESKI)
    try:
        os.symlink(gercek, baglanti)
    except (OSError, NotImplementedError):
        print("symlink testi atlandı (izin yok)")
    else:
        assert calistir(GECEN, baglanti)[0] == 0
        assert os.path.islink(baglanti) and oku(gercek) == oku(GECEN)
        os.unlink(baglanti)
    os.unlink(gercek)

    # Kullanım hataları
    assert calistir()[0] == 2
    assert calistir(os.path.join(d, "olmayan.md"), hedef)[0] == 2
    assert oku(hedef) == ESKI

print("teslim testleri geçti")
