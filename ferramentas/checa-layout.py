"""Confere o mapa da flash da G7 (/proc/mtd) contra o da V1.0 de 4 MB. So LEITURA.
Uso (com a ponte aberta): python checa-layout.py"""
from ponte import run, ok, pare

ESPERADO = {
    "mtd0": ("00400000", "whole"),
    "mtd1": ("00020000", "uboot"),
    "mtd2": ("00170000", "kernel"),
    "mtd3": ("00240000", "rootfs"),
    "mtd4": ("00020000", "misc"),
    "mtd5": ("00010000", "hwconfig"),
}
rc, out = run("cat /proc/mtd")
print(out)
achado = {}
for linha in out.splitlines():
    p = linha.split()
    if len(p) >= 4 and p[0].startswith("mtd"):
        achado[p[0].rstrip(":")] = (p[1], p[2], p[3].strip('"'))
erros = []
for dev, (tam, nome) in ESPERADO.items():
    a = achado.get(dev)
    if not a:
        erros.append("%s nao existe" % dev)
    elif a[0] != tam or a[2] != nome or a[1] != "00001000":
        erros.append("%s = %s %s %s (esperado %s 00001000 %s)" % (dev, a[0], a[1], a[2], tam, nome))
if erros:
    for e in erros:
        print("  diferenca:", e)
    pare("o mapa da flash NAO e o da V1.0 de 4 MB. Nao continue com a fase 3.")
ok("mapa da flash igual ao da V1.0 de 4 MB")
