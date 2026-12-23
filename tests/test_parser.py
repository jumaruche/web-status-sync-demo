import pytest

from status_sync.parser import PaginaInesperada, ler_pagina

PAGINA = """
<table id="detalhes">
  <tr><th>Situação</th><td> Em análise </td></tr>
  <tr><th>Próxima data</th><td>15/03/2027</td></tr>
</table>
"""


def test_le_situacao_e_proxima_data():
    assert ler_pagina(PAGINA) == ("Em análise", "15/03/2027")


def test_traco_significa_sem_data():
    html = PAGINA.replace("15/03/2027", "—")
    assert ler_pagina(html) == ("Em análise", None)


def test_pagina_sem_tabela_e_erro_claro():
    with pytest.raises(PaginaInesperada):
        ler_pagina("<p>Manutenção</p>")


def test_tabela_sem_situacao_e_erro_claro():
    with pytest.raises(PaginaInesperada, match="situação"):
        ler_pagina('<table id="detalhes"><tr><th>Outro</th><td>x</td></tr></table>')
