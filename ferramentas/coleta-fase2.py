"""Coleta o diagnostico OMCI do firmware TP-Link/TripleOxygen. So LEITURA.
Uso (fibra ligada, ponte aberta): python coleta-fase2.py ARQUIVO_DE_SAIDA
O arquivo contem identificadores da conexao: guarde em local privado."""
import sys
from ponte import run, ok

CMDS = [
    "cat /proc/mtd",
    "gccli sys show",
    "gccli consoleRedir on",
    "gc_omcicli stats dump",    # estado GPON, OLT vendor, contadores OMCI
    "gc_omcicli mib get 256",   # ONU-G (traffic management option, serial)
    "gc_omcicli mib get 257",   # ONU2-G
    "gc_omcicli mib get 131",   # OLT-G
    "gc_omcicli mib get 262",   # T-CONT
    "gc_omcicli mib get 268",   # GEM port network CTP
    "gc_omcicli mib get 266",   # GEM interworking TP
    "gc_omcicli mib get 130",   # mapeador 802.1p
    "gc_omcicli mib get 84",    # VLAN tagging filter (VLANs)
    "gc_omcicli mib get 171",   # Extended VLAN tagging (regras; association type 10 = VEIP)
    "gccli consoleRedir off",
]
if len(sys.argv) != 2:
    raise SystemExit("uso: python coleta-fase2.py ARQUIVO_DE_SAIDA")
arq = sys.argv[1]
with open(arq, "w", encoding="utf-8") as f:
    for c in CMDS:
        print(">>>", c, flush=True)
        rc, out = run(c + "; sleep 2", timeout=120)
        f.write("\n### %s  (saida %d)\n%s\n" % (c, rc, out))
        f.flush()
ok("diagnostico salvo em %s" % arq)
