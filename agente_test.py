import socket
import os
import glob
import json
import subprocess
import urllib.request

IP_MAESTRO = "10.213.1.49"
PUERTO = 8000

def obtener_gpu():
    try:
        cmd = ["powershell", "-Command", "(Get-CimInstance Win32_VideoController).Name"]
        salida = subprocess.check_output(cmd, creationflags=0x08000000).decode("utf-8", errors="ignore")
        gpus = [linea.strip() for linea in salida.splitlines() if linea.strip()]
        return ", ".join(gpus) if gpus else "Desconocida"
    except Exception:
        return "No detectada"

def buscar_ejecutable(patrones):
    for patron in patrones:
        encontrados = sorted(glob.glob(patron), reverse=True)
        if encontrados:
            return encontrados[0]
    return None

def main():
    blender = buscar_ejecutable([
        r"C:\Program Files\Blender Foundation\Blender*\blender.exe"
    ])
    maya = buscar_ejecutable([
        r"C:\Program Files\Autodesk\Maya*\bin\Render.exe"
    ])

    payload = {
        "hostname": socket.gethostname(),
        "cpu_cores": os.cpu_count(),
        "gpu": obtener_gpu(),
        "blender": blender,
        "maya": maya
    }

    req = urllib.request.Request(
        f"http://{IP_MAESTRO}:{PUERTO}/registrar",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            print("Registro exitoso en el Maestro:", resp.read().decode())
    except Exception as e:
        print(f"Error al conectar con el Maestro ({IP_MAESTRO}:{PUERTO}): {e}")

if __name__ == "__main__":
    main()