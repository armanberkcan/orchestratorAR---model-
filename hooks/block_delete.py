"""PreToolUse hook (Bash|PowerShell): kalıcı silme komutlarını reddeder (exit 2 + neden, stderr).

Kural: silme = çöp kutusu / Geri Dönüşüm Kutusu; kalıcı silme yok. Ağ yok, dosya yok; yalnız stdin JSON okunur.
Sade örnek sürüm: komutu kelime düzeyinde tarar, tırnak içini de tarar (yanlış pozitif > kaçırma).
shortcut: kodlanmış komut (-EncodedCommand), iex/eval ile çalışma anında kurulan metin, takma ad ayrıştırılmaz;
bu bir korkuluktur, sandbox değil.
Bilinen atlatmalar: sarmalayıcı önek (env/command/nohup/time/busybox rm), `cmd /c del`, betik tek satırı
(python -c shutil.rmtree, node -e rmSync), `rsync --delete`, `git reset --hard`; `--cached` istisnası komutun
herhangi yerinde eşleşir; Write aracıyla üzerine yazma kapsam dışıdır. Ciddi kullanımda tam ayrıştırıcı (heredoc, alt kabuk, bash -c) ve geniş test yazın.
"""
import json
import re
import sys

AYRAC = r"(?:^|[;&|\n(`'\"{]|\$\()\s*"
SILICI = re.compile(AYRAC + r"(?:sudo\s+)?(?:/bin/|/usr/bin/)?"
                    r"(rm|rmdir|unlink|shred|del|erase|rd|remove-item|ri)(?=\s|$)", re.I)
DIGER = [
    re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?rm\b(?!.*--cached)", re.I),  # git rm --cached yalnız indeksten çıkarır
    re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?clean\b(?!.*\s-n\b)(?!.*--dry-run)", re.I),
    re.compile(r"\bfind\b.*\s-delete\b", re.I),
    re.compile(r"\bxargs\s+(?:-\S+\s+)*rm\b", re.I),
    re.compile(r"(\.|::)\s*delete\s*\(", re.I),  # [IO.File]::Delete(...), $f.Delete()
    re.compile(r"deletepermanently", re.I),
]
MESAJ = ("Kalıcı silme yasak; çöp kutusuna taşıyın. Windows: PowerShell "
         "[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile(yol,'OnlyErrorDialogs','SendToRecycleBin') "
         "(klasör: DeleteDirectory). macOS/Linux: `trash <yol>` ya da `gio trash <yol>`.")


def ihlal(komut):
    """Komut kalıcı silme içeriyorsa True."""
    return bool(SILICI.search(komut)) or any(k.search(komut) for k in DIGER)


def main():
    try:
        veri = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        komut = (veri.get("tool_input") or {}).get("command") or ""
    except Exception:
        sys.exit(0)  # okunamayan girdi: fail-open (tek hata tüm kabuğu kilitlemesin)
    if ihlal(komut):
        sys.stderr.write(MESAJ + "\n")
        sys.exit(2)  # exit 2 = araç çağrısı engellenir, stderr modele gider
    sys.exit(0)


if __name__ == "__main__":
    main()
