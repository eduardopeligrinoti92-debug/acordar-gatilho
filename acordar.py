#!/usr/bin/env python3
"""Roda no celular Android em casa (Termux). Escuta o gatilho no GitHub
e envia o magic packet em broadcast na rede local para ligar o PC Thunder."""
import socket
import time
import urllib.request

URL_GATILHO = "https://raw.githubusercontent.com/eduardopeligrinoti92-debug/acordar-gatilho/main/gatilho.txt"
MAC = "C8-7F-54-D1-40-23"
DESTINOS = [("10.0.0.255", 9), ("10.0.0.249", 9), ("255.255.255.255", 9)]

mac_bytes = bytes.fromhex(MAC.replace("-", ""))
packet = b"\xff" * 6 + mac_bytes * 16


def acordar():
    for _ in range(5):
        for ip, porta in DESTINOS:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            s.sendto(packet, (ip, porta))
            s.close()
        time.sleep(0.5)
    print("Magic packet enviado", time.strftime("%H:%M:%S"), flush=True)


def ler_gatilho():
    # Query unica a cada leitura: sem isso o CDN do GitHub pode segurar
    # a versao antiga do gatilho por ate ~5 minutos.
    url = f"{URL_GATILHO}?t={int(time.time())}"
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read().decode().strip()


ultimo = None
print("Escutando gatilho...", flush=True)
while True:
    try:
        atual = ler_gatilho()
        if ultimo is None:
            ultimo = atual
            print("Gatilho inicial:", atual, flush=True)
        elif atual != ultimo:
            ultimo = atual
            print("Gatilho novo:", atual, flush=True)
            acordar()
    except Exception as e:
        print("Erro (tentando de novo):", e, flush=True)
    time.sleep(15)
