"""Servidor local do ARA 954 (só 127.0.0.1, só stdlib)."""
from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .core import comparar, demo
from .web import PAGINA_HTML

PORTA_PADRAO = 9540


class Manipulador(BaseHTTPRequestHandler):
    def _enviar(self, status, corpo, tipo):
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _json(self, status, valor):
        self._enviar(status, json.dumps(valor, ensure_ascii=False).encode(),
                     "application/json; charset=utf-8")

    def do_GET(self):  # noqa: N802
        rota = self.path.split("?")[0]
        if rota == "/":
            self._enviar(200, PAGINA_HTML.encode(), "text/html; charset=utf-8")
        elif rota == "/api/health":
            self._json(200, {"ok": True, "agente": "ara954", "porta": PORTA_PADRAO,
                             "nome": "Hardware de IA", "simulacao_rotulada": True})
        elif rota == "/api/demo":
            self._json(200, demo())
        else:
            self._json(404, {"erro": "rota desconhecida"})

    def do_POST(self):  # noqa: N802
        if self.path.split("?")[0] != "/api/comparar":
            self._json(404, {"erro": "rota desconhecida"})
            return
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
            if tamanho > 64 * 1024:
                raise ValueError("corpo grande demais (máx. 64 KB)")
            bruto = self.rfile.read(tamanho) if tamanho else b"{}"
            entrada = json.loads(bruto.decode() or "{}")
            self._json(200, comparar(entrada))
        except (ValueError, json.JSONDecodeError) as e:
            self._json(400, {"erro": str(e)})

    def log_message(self, *args):  # silêncio no terminal
        pass


def servir(porta=PORTA_PADRAO):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 954 — Hardware de IA em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
