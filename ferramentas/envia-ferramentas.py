"""Envia g7dump e g7flash para a RAM da G7 (/var/tmp) e confere byte a byte:
o proprio g7dump devolve cada arquivo enviado e comparamos com o original.
NAO grava nada na flash.
Uso (ponte aberta): python envia-ferramentas.py [PASTA_DOS_BINARIOS]
(padrao: esta pasta, onde o README manda compilar g7dump e g7flash)"""
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path
from ponte import run, ok, pare

AQUI = Path(__file__).resolve().parent
BIN = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI
tmp = Path(tempfile.gettempdir())


def py(*args):
    return subprocess.call([sys.executable, *args], cwd=AQUI)


for i, nome in enumerate(("g7dump", "g7flash")):
    local = BIN / nome
    print("\n--- enviando %s (%d bytes) ---" % (nome, local.stat().st_size), flush=True)
    if py("upload.py", str(local), "/var/tmp/" + nome) != 0:
        pare("falhou o envio de " + nome)
    # confere: o proprio g7dump devolve o arquivo enviado e comparamos com o original
    copia = tmp / (nome + ".conferencia")
    if py("fetch.py", "/var/tmp/" + nome, str(copia), str(2390 + i)) != 0:
        pare("nao consegui ler de volta " + nome)
    a, b = local.read_bytes(), copia.read_bytes()
    copia.unlink()
    if a != b:
        pare("%s chegou diferente na G7 (crc local %08x, G7 %08x)" % (nome, zlib.crc32(a), zlib.crc32(b)))
    print("%s conferido: identico (crc32 %08x)" % (nome, zlib.crc32(a)))
run("chmod +x /var/tmp/g7dump /var/tmp/g7flash")
ok("g7dump e g7flash estao na RAM da G7 e conferem com o original")
