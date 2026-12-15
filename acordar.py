#!/usr/bin/env python3
"""Celular em casa (Termux): escuta mudanca no repo acordar-gatilho via
git ls-remote (sem cache) e envia magic packet em broadcast local."""
import socket, subprocess, time

REPO = "https://github.com/eduardopeligrinoti92-debug/acordar-gatilho.git"
MAC = "C8-7F-54-D1-40-23"
DESTINOS = [("10.0.0.255", 9), ("10.0.0.249", 9), ("255.255.255.255", 9)]
packet = b"\xff" * 6 + bytes.fromhex(MAC.replace("-", "")) * 16

def acordar():
    for _ in range(5):
        for ip, porta in DESTINOS:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            s.sendto(packet, (ip, porta)); s.close()
        time.sleep(0.5)
    print("Magic packet enviado", time.strftime("%H:%M:%S"), flush=True)

def versao():
    out = subprocess.run(["git", "ls-remote", REPO, "HEAD"],
                         capture_output=True, text=True, timeout=20)
    return out.stdout.split()[0] if out.stdout.split() else None

ultimo = None
print("Escutando gatilho...", flush=True)
while True:
    try:
        atual = versao()
        if atual and ultimo is None:
            ultimo = atual; print("Versao inicial:", atual[:8], flush=True)
        elif atual and atual != ultimo:
            ultimo = atual; print("Gatilho novo:", atual[:8], flush=True); acordar()
    except Exception as e:
        print("Erro (tentando de novo):", e, flush=True)
    time.sleep(15)
