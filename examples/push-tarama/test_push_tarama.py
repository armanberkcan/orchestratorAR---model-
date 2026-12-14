"""push_tarama.py testleri (yalnız standart kütüphane). Çalıştır: python3 examples/push-tarama/test_push_tarama.py
Hassas örnekler parçalanarak yazılır: bu dosyanın kendisi taramada bulgu vermesin."""
import io
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import push_tarama as pt  # noqa: E402

AT = "@"
EPOSTA = "ali.veli" + AT + "ornek-kurum.com.tr"
YOL = "C:" + "\\Users\\" + "aliveli\\proje"
TOKEN = "gh" + "p_" + "a1" * 18
kurallar, _ = pt.kurallar_oku(None)


def bul(metin):
    b = []
    pt.tara("x", metin, kurallar, False, b)
    return [s.split(": ", 1)[1].split(" (")[0] for s in b]


assert bul(f"yaz: {EPOSTA}") == ["e-posta"]
assert bul("1+t" + AT + "users.noreply.github.com, a" + AT + "example.com, logo" + AT + "2x.png") == []
assert bul(YOL) == ["kullanıcı yolu"] and bul("/home/" + "aliveli/x") == ["kullanıcı yolu"]
assert bul("C:" + "\\Users\\<ad>\\x, //c/Users/" + "%USERNAME%/x, /home/user/x") == []  # yer tutucular
assert bul(f"t = {TOKEN}") == ["GitHub token"]
assert bul("api_key = '" + "Z" * 24 + "'") == ["anahtar ataması"]
assert bul("integrity sha512-" + "Q" * 40) == []  # çıplak hash: anahtar adı yok

with tempfile.TemporaryDirectory() as d:
    liste = os.path.join(d, "yasakli.txt")
    with open(liste, "w", encoding="utf-8") as f:
        f.write("# yorum\nGizliSoyad\n!LICENSE\n")
    depo = os.path.join(d, "depo")
    g = ["git", "-C", depo, "-c", "user.name=t", "-c", "user.email=t" + AT + "example.com"]
    subprocess.run(["git", "init", "-q", depo], check=True)
    for ad, metin in (("README.md", "temiz\n"), ("LICENSE", "Copyright GizliSoyad\n")):
        with open(os.path.join(depo, ad), "w", encoding="utf-8") as f:
            f.write(metin)
    subprocess.run(g + ["add", "."], check=True)
    subprocess.run(g + ["commit", "-qm", "ilk"], check=True)

    def calis(*arg):
        out = io.StringIO()
        with redirect_stdout(out):
            kod = pt.main([depo, "--liste", liste, *arg])
        return kod, out.getvalue()

    assert calis() == (0, "TEMİZ\n"), calis()  # LICENSE istisnada: liste eşleşmesi susar
    with open(os.path.join(depo, "README.md"), "a", encoding="utf-8") as f:
        f.write(f"GizliSoyad\n{EPOSTA}\n")
    subprocess.run(g + ["commit", "-qam", "ikinci " + YOL], check=True)
    kod, out = calis()
    assert kod == 1 and "README.md:2: yasaklı liste satır 2 (Giz***)" in out and "README.md:3: e-posta (ali***)" in out, out
    assert "(mesaj): kullanıcı yolu" in out and ":README.md:3: e-posta" in out and "BULGU:" in out, out  # commit geçmişi
    assert EPOSTA not in out, "değer maskelenmeli"
    with open(liste, "a", encoding="utf-8") as f:
        f.write("(\n")
    assert calis()[0] == 2  # geçersiz regex
    assert pt.main([d]) == 2  # git deposu değil
print("push_tarama: tüm testler geçti")
