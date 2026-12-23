import json
from pathlib import Path

import pytest

from status_sync.fake_portal import criar_servidor
import threading

from status_sync.portal import PortalClient
from status_sync.sync import DestinoJson, carregar_fila, sincronizar

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture()
def portal_url():
    servidor = criar_servidor(RAIZ / "portal_fake")
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{servidor.server_port}"
    servidor.shutdown()


def test_fluxo_completo_com_portal_ficticio(portal_url, tmp_path):
    saida = tmp_path / "resultados.json"
    cliente = PortalClient(portal_url, espera_inicial=0, dormir=lambda _: None)

    resultados = sincronizar(carregar_fila(RAIZ / "data" / "fila.json"), cliente, DestinoJson(saida))

    por_item = {r.item_id: r for r in resultados}
    assert por_item["A-001"].status == "Em análise"
    assert por_item["A-002"].proxima_data == "15/03/2027"
    # o 0003 responde 503 duas vezes e funciona na terceira tentativa
    assert por_item["A-003"].status == "Concluído"
    # uma página diferente do esperado e um item inexistente viram erro, sem derrubar a fila
    assert "página inesperada" in por_item["A-004"].erro
    assert "não encontrado" in por_item["A-005"].erro
    assert len(json.loads(saida.read_text(encoding="utf-8"))) == 5
