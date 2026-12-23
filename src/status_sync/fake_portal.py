"""Portal fictício para a demonstração: serve as páginas de `portal_fake/`.

O item 0003 responde 503 nas duas primeiras vezes, para mostrar as retentativas.
"""
from __future__ import annotations

import threading
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def criar_servidor(pasta: Path, porta: int = 0) -> ThreadingHTTPServer:
    pasta = pasta.resolve()
    chamadas: Counter[str] = Counter()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802 (nome exigido pelo http.server)
            arquivo = pasta / self.path.removeprefix("/processo/").lstrip("/")
            chamadas[self.path] += 1
            if "0003" in self.path and chamadas[self.path] <= 2:
                self.send_response(503)
                self.end_headers()
                return
            if not arquivo.is_file() or pasta not in arquivo.resolve().parents:
                self.send_response(404)
                self.end_headers()
                return
            corpo = arquivo.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def log_message(self, *args) -> None:  # silencia o log padrão
            pass

    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def iniciar_em_segundo_plano(pasta: Path) -> tuple[ThreadingHTTPServer, str]:
    servidor = criar_servidor(pasta)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor, f"http://127.0.0.1:{servidor.server_port}"
