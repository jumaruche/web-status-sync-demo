import pytest
import requests

from status_sync.models import Item
from status_sync.portal import ItemNaoEncontrado, PortalClient, PortalIndisponivel

ITEM = Item("A-1", "0001", 2026)


class Resposta:
    def __init__(self, status_code, text=""):
        self.status_code, self.text = status_code, text


class SessaoFalsa:
    def __init__(self, *respostas):
        self.respostas = list(respostas)
        self.chamadas = 0

    def get(self, url, timeout):
        self.chamadas += 1
        resposta = self.respostas.pop(0)
        if isinstance(resposta, Exception):
            raise resposta
        return resposta


def cliente(sessao, esperas):
    return PortalClient("http://portal.local", tentativas=3, espera_inicial=1, dormir=esperas.append, sessao=sessao)


def test_tenta_de_novo_com_espera_crescente():
    esperas: list[float] = []
    sessao = SessaoFalsa(Resposta(503), requests.ConnectionError(), Resposta(200, "ok"))
    assert cliente(sessao, esperas).buscar_html(ITEM) == "ok"
    assert sessao.chamadas == 3
    assert esperas == [1, 2]


def test_desiste_depois_das_tentativas():
    esperas: list[float] = []
    sessao = SessaoFalsa(Resposta(503), Resposta(503), Resposta(500))
    with pytest.raises(PortalIndisponivel, match="HTTP 500 após 3 tentativas"):
        cliente(sessao, esperas).buscar_html(ITEM)
    assert esperas == [1, 2]


def test_404_nao_repete():
    sessao = SessaoFalsa(Resposta(404))
    with pytest.raises(ItemNaoEncontrado):
        cliente(sessao, []).buscar_html(ITEM)
    assert sessao.chamadas == 1
