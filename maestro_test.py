from http.server import HTTPServer, BaseHTTPRequestHandler
import json

nodos_conectados = {}

class ManejadorMaestro(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/registrar":
            largo = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(largo).decode("utf-8"))
            ip = self.client_address[0]
            nodos_conectados[ip] = datos

            print(f"\n[+] Nodo conectado: {datos['hostname']} ({ip})")
            print(f"    CPU: {datos['cpu_cores']} hilos | GPU: {datos['gpu']}")
            print(f"    Blender: {datos['blender'] or 'NO ENCONTRADO'}")
            print(f"    Maya:    {datos['maya'] or 'NO ENCONTRADO'}")

            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass  # Silencia logs HTTP innecesarios

if __name__ == "__main__":
    puerto = 8000
    print(f"Maestro escuchando en 0.0.0.0:{puerto} ... Esperando nodos...")
    HTTPServer(("0.0.0.0", puerto), ManejadorMaestro).serve_forever()