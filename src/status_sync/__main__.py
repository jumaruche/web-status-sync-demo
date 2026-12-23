"""Uso: python -m status_sync --demo   (portal fictício local)
       python -m status_sync --url https://seu-portal.exemplo --fila data/fila.json
"""
from __future__ import annotations

import argparse
import logging
from pathlib import Path

from .fake_portal import iniciar_em_segundo_plano
from .portal import PortalClient
from .sync import DestinoJson, carregar_fila, sincronizar

RAIZ = Path(__file__).resolve().parents[2]


def main() -> None:
    argumentos = argparse.ArgumentParser(description="Coleta o status de uma fila de itens em um portal.")
    argumentos.add_argument("--demo", action="store_true", help="usa o portal fictício local")
    argumentos.add_argument("--url", help="endereço base do portal")
    argumentos.add_argument("--fila", type=Path, default=RAIZ / "data" / "fila.json")
    argumentos.add_argument("--saida", type=Path, default=RAIZ / "data" / "resultados.json")
    opcoes = argumentos.parse_args()
    if not opcoes.demo and not opcoes.url:
        argumentos.error("informe --demo ou --url")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    servidor = None
    url = opcoes.url
    if opcoes.demo:
        servidor, url = iniciar_em_segundo_plano(RAIZ / "portal_fake")
    try:
        sincronizar(carregar_fila(opcoes.fila), PortalClient(url), DestinoJson(opcoes.saida))
    finally:
        if servidor:
            servidor.shutdown()


if __name__ == "__main__":
    main()
