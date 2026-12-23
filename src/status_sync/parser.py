"""Lê a página de um item e devolve o status e a próxima data, se houver."""
from __future__ import annotations

from bs4 import BeautifulSoup


class PaginaInesperada(Exception):
    """A página não tem a estrutura esperada (o portal mudou ou o item não existe)."""


def ler_pagina(html: str) -> tuple[str, str | None]:
    sopa = BeautifulSoup(html, "html.parser")
    tabela = sopa.select_one("table#detalhes")
    if tabela is None:
        raise PaginaInesperada("tabela de detalhes não encontrada")

    campos: dict[str, str] = {}
    for linha in tabela.select("tr"):
        rotulo, valor = linha.find("th"), linha.find("td")
        if rotulo and valor:
            campos[rotulo.get_text(strip=True).lower()] = valor.get_text(strip=True)

    if "situação" not in campos:
        raise PaginaInesperada("campo 'situação' ausente")
    proxima = campos.get("próxima data") or None
    return campos["situação"], None if proxima in (None, "—") else proxima
