"""Percorre a fila, consulta o portal e junta os resultados.

Uma falha em um item nunca interrompe os demais: ela vira um `Resultado` com `erro`.
"""
from __future__ import annotations

import json
import logging
from collections.abc import Iterable
from pathlib import Path
from typing import Protocol

from .models import Item, Resultado
from .parser import PaginaInesperada, ler_pagina
from .portal import ItemNaoEncontrado, PortalClient, PortalIndisponivel

log = logging.getLogger("status_sync")


class Destino(Protocol):
    """Onde os resultados são gravados. Troque por uma planilha, um banco ou uma API."""

    def gravar(self, resultados: list[Resultado]) -> None: ...


class DestinoJson:
    def __init__(self, caminho: Path) -> None:
        self.caminho = caminho

    def gravar(self, resultados: list[Resultado]) -> None:
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        dados = [r.to_dict() for r in resultados]
        self.caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def carregar_fila(caminho: Path) -> list[Item]:
    return [Item(**linha) for linha in json.loads(caminho.read_text(encoding="utf-8"))]


def consultar(item: Item, portal: PortalClient) -> Resultado:
    try:
        situacao, proxima = ler_pagina(portal.buscar_html(item))
    except ItemNaoEncontrado as erro:
        return Resultado(item.id, erro=f"não encontrado: {erro}")
    except PortalIndisponivel as erro:
        return Resultado(item.id, erro=f"portal indisponível: {erro}")
    except PaginaInesperada as erro:
        return Resultado(item.id, erro=f"página inesperada: {erro}")
    return Resultado(item.id, status=situacao, proxima_data=proxima)


def sincronizar(itens: Iterable[Item], portal: PortalClient, destino: Destino) -> list[Resultado]:
    resultados: list[Resultado] = []
    for item in itens:
        resultado = consultar(item, portal)
        nivel = logging.INFO if resultado.ok else logging.WARNING
        log.log(nivel, json.dumps(resultado.to_dict(), ensure_ascii=False))
        resultados.append(resultado)
    destino.gravar(resultados)
    falhas = sum(1 for r in resultados if not r.ok)
    log.info("concluído: %d itens, %d com falha", len(resultados), falhas)
    return resultados
