"""Backup completo da flash do G7, com todas as conferencias. So LEITURA no G7.
Cria PASTA/AAAAMMDD-HHMMSS/ com mtd0 (2x), mtd1..mtd5, firmware.bin e SHA256.txt.
Uso (ponte aberta, g7dump ja enviado): python backup-completo.py PASTA
Use uma PASTA privada, fora do repositorio: o backup tem calibracao e identificadores."""
import hashlib
import subprocess
import sys
import time
from pathlib import Path
from ponte import ok, pare

AQUI = Path(__file__).resolve().parent
# nome, tamanho, posicao dentro do mtd0 (layout de fabrica da V1.0 de 4 MB)
PARTES = [
    ("mtd1-uboot", 0x020000, 0x000000),
    ("mtd2-kernel", 0x170000, 0x020000),
    ("mtd3-rootfs", 0x240000, 0x190000),
    ("mtd4-misc", 0x020000, 0x3D0000),
    ("mtd5-hwconfig", 0x010000, 0x3F0000),
]
FLASH = 0x400000
FIRMWARE = 0x3B0000

if len(sys.argv) != 2:
    raise SystemExit("uso: python backup-completo.py PASTA_PRIVADA_FORA_DO_REPOSITORIO")
destino = Path(sys.argv[1]) / time.strftime("%Y%m%d-%H%M%S")
if destino.exists():
    raise SystemExit("PARE: %s ja existe; nada foi sobrescrito." % destino)
destino.mkdir(parents=True)
print("Salvando em", destino, flush=True)


def baixa(dev, nome, porta):
    arq = destino / (nome + ".bin")
    print("\n--- lendo %s ---" % dev, flush=True)
    if subprocess.call([sys.executable, "fetch.py", dev, str(arq), str(porta)], cwd=AQUI) != 0:
        pare("a leitura de %s falhou ou o CRC32 nao bateu. Rode de novo." % dev)
    return arq.read_bytes()


a = baixa("/dev/mtd0", "mtd0-a", 2401)
b = baixa("/dev/mtd0", "mtd0-b", 2402)
if len(a) != FLASH:
    pare("mtd0 tem %d bytes (esperado %d)" % (len(a), FLASH))
if a != b:
    pare("as duas leituras da flash inteira sao DIFERENTES")
print("\nmtd0: duas leituras identicas, %d bytes" % len(a))

partes = {}
for i, (nome, tam, pos) in enumerate(PARTES):
    dev = "/dev/" + nome.split("-")[0]
    d = baixa(dev, nome, 2403 + i)
    if len(d) != tam:
        pare("%s tem %d bytes (esperado %d)" % (nome, len(d), tam))
    if d != a[pos:pos + tam]:
        pare("%s nao e igual ao trecho correspondente do mtd0" % nome)
    print("%s: %d bytes, igual ao trecho do mtd0" % (nome, len(d)))
    partes[nome] = d

fw = partes["mtd2-kernel"] + partes["mtd3-rootfs"]
if len(fw) != FIRMWARE or fw[:4] != b"\x03\x00\x00\x03":
    pare("firmware.bin montado esta errado")
(destino / "firmware.bin").write_bytes(fw)

linhas = []
for f in sorted(destino.glob("*.bin")):
    linhas.append("%s  %s" % (hashlib.sha256(f.read_bytes()).hexdigest(), f.name))
(destino / "SHA256.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
print("\n" + "\n".join(linhas))
ok("BACKUP OK em %s\n  Copie esta pasta para fora do PC antes de gravar qualquer coisa." % destino)
