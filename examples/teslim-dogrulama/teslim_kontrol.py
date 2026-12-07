"""Teslim öncesi doğrulama: aday rapor kontrolden geçerse hedefe atomik yazılır, geçmezse eski sürüm kalır.

Kullanım: python3 examples/teslim-dogrulama/teslim_kontrol.py <aday.md> <hedef.md>
Kontroller: boş olmayan '## Özet' bölümü, en az bir http(s) kaynak linki.
Çıkış kodu: 0 teslim edildi, 1 reddedildi (hedef değişmedi), 2 kullanım/okuma hatası.
"""
import os
import re
import shutil
import sys
import tempfile

OZET = re.compile(r"^## Özet[ \t]*\r?\n\s*(?!#)\S", re.M)  # başlıktan sonra başka başlık değil, metin gelmeli
LINK = re.compile(r"https?://\S+")


def kontrol(metin):
    """Kalan kontrollerin nedenlerini döner; boş liste = geçti."""
    nedenler = []
    if not OZET.search(metin):
        nedenler.append("'## Özet' bölümü yok ya da boş")
    if not LINK.search(metin):
        nedenler.append("kaynak linki (http/https) yok")
    return nedenler


def atomik_yaz(hedef, metin):
    """Aynı klasörde geçici dosyaya yazar, sonra os.replace ile tek adımda değiştirir."""
    hedef = os.path.realpath(hedef)  # symlink ise bağlantı korunur, gösterdiği dosya güncellenir
    klasor = os.path.dirname(hedef)
    fd, gecici = tempfile.mkstemp(dir=klasor, prefix=".teslim-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(metin)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(hedef):
            shutil.copymode(hedef, gecici)  # mkstemp 0600 açar; eski dosyanın izinleri korunsun
        os.replace(gecici, hedef)
    except BaseException:
        os.unlink(gecici)  # yarım geçici dosya kalmasın; hedefe dokunulmadı
        raise


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    aday, hedef = argv[1], argv[2]
    try:
        with open(aday, encoding="utf-8", newline="") as f:
            metin = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 2
    nedenler = kontrol(metin)
    if nedenler:
        print("REDDEDİLDİ: hedef değişmedi (eski sürüm duruyor)")
        for n in nedenler:
            print(f"  - {n}")
        return 1
    try:
        atomik_yaz(hedef, metin)
    except OSError as e:
        print(f"HATA: yazılamadı, hedef değişmedi: {e}", file=sys.stderr)
        return 2
    print(f"TESLİM EDİLDİ: {hedef}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolunda Türkçe karakter
    sys.exit(main(sys.argv))
