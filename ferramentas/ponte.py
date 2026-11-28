"""Funcoes comuns: falar com a ponte Telnet (g7bridge.py) em 127.0.0.1:2323.
Mesmo protocolo usado por fetch.py, upload.py e flashrun.py."""
import re
import socket

END = re.compile(rb"__FIM_\d{13}(\d+)__$")


def run(cmd, timeout=180):
    """Roda um comando na G7 pela ponte. Devolve (codigo_de_saida, texto)."""
    try:
        c = socket.create_connection(("127.0.0.1", 2323), timeout=timeout)
    except OSError:
        raise SystemExit("PARE: a ponte nao esta aberta. Rode 'python g7bridge.py' em outra janela e faca o login.")
    c.sendall(("RUN " + cmd + "\n").encode())
    data = b""
    while True:
        d = c.recv(65536)
        if not d:
            break
        data += d
        m = END.search(data)
        if m:
            c.close()
            txt = data.decode("latin-1").replace("\r", "")
            # tira a primeira linha (eco do comando) e o marcador final
            body = txt.split("\n", 1)[1] if "\n" in txt else txt
            body = re.sub(r"__FIM_\d+__\s*$", "", body)
            return int(m.group(1)), body
    raise SystemExit("PARE: a ponte nao respondeu (Telnet caiu?).")


def ok(msg):
    print("\n" + "=" * 60 + "\n  OK: " + msg + "\n" + "=" * 60)


def pare(msg):
    print("\n" + "!" * 60 + "\n  PARE: " + msg + "\n" + "!" * 60)
    raise SystemExit(1)
