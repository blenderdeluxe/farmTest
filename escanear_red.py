import socket
import subprocess
import json
from concurrent.futures import ThreadPoolExecutor

RANGO_PUESTOS = range(1, 41)  # Busca del 01 al 40
PUERTOS_PRUEBA = [5405, 445, 135]  # NetSupport, SMB, RPC

def puerto_abierto(ip, puerto, timeout=0.8):
    try:
        with socket.create_connection((ip, puerto), timeout=timeout):
            return True
    except OSError:
        return False

def responder_ping(ip):
    comando = ["ping", "-n", "2", "-w", "800", ip]
    res = subprocess.run(
        comando,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=0x08000000
    )
    return res.returncode == 0

def verificar_puesto(numero, prefijo_sala, mi_hostname):
    hostname = f"{prefijo_sala}{numero:02d}"
    if hostname == mi_hostname:
        return None

    # 1. Resuelve la IP real del equipo en el DNS (sin importar la subred)
    try:
        ip = socket.gethostbyname(hostname)
    except socket.gaierror:
        return None

    # 2. Verifica si está encendido probando el puerto de NetSupport/Windows o ping
    online = any(puerto_abierto(ip, p) for p in PUERTOS_PRUEBA) or responder_ping(ip)
    if online:
        return {"ip": ip, "hostname": hostname}
    return None

def main():
    mi_hostname = socket.gethostname().split(".")[0].upper()
    prefijo_sala = mi_hostname[:-2]

    print(f"Equipo actual: {mi_hostname}")
    print(f"Buscando puestos {prefijo_sala}01 .. {prefijo_sala}40 ...\n")

    nodos_sala = []
    with ThreadPoolExecutor(max_workers=20) as executor:
        resultados = executor.map(
            lambda n: verificar_puesto(n, prefijo_sala, mi_hostname),
            RANGO_PUESTOS
        )
        for nodo in resultados:
            if nodo:
                nodos_sala.append(nodo)
                print(f"[ONLINE] {nodo['ip']:<15} | {nodo['hostname']}")

    with open("nodos_sala.json", "w", encoding="utf-8") as f:
        json.dump(nodos_sala, f, indent=4)

    print(f"\nEscaneo finalizado. {len(nodos_sala)} equipos de tu sala encontrados.")
    print("Listado guardado en 'nodos_sala.json'.")

if __name__ == "__main__":
    main()