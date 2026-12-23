"""Cliente HTTP do portal, com retentativas e espera crescente entre elas."""
from __future__ import annotations

import time
from collections.abc import Callable

import requests

from .models import Item


class PortalIndisponivel(Exception):
    """O portal não respondeu com sucesso depois de todas as tentativas."""


class ItemNaoEncontrado(Exception):
    pass


class PortalClient:
    def __init__(
        self,
        base_url: str,
        tentativas: int = 3,
        espera_inicial: float = 0.2,
        dormir: Callable[[float], None] = time.sleep,
        sessao: requests.Session | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.tentativas = tentativas
        self.espera_inicial = espera_inicial
        self._dormir = dormir
        self._sessao = sessao or requests.Session()

    def buscar_html(self, item: Item) -> str:
        url = f"{self.base_url}/processo/{item.ano}-{item.numero}.html"
        ultima_falha = "sem resposta"
        for tentativa in range(1, self.tentativas + 1):
            try:
                resposta = self._sessao.get(url, timeout=5)
            except requests.RequestException as erro:
                ultima_falha = f"{type(erro).__name__}"
            else:
                if resposta.status_code == 200:
                    return resposta.text
                if resposta.status_code == 404:
                    raise ItemNaoEncontrado(f"item {item.id} não existe no portal")
                ultima_falha = f"HTTP {resposta.status_code}"
            if tentativa < self.tentativas:
                self._dormir(self.espera_inicial * 2 ** (tentativa - 1))
        raise PortalIndisponivel(f"{ultima_falha} após {self.tentativas} tentativas")
