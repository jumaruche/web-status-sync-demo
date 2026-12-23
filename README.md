# web-status-sync-demo

**EN:** A small, self-contained sample of a scheduled "collect status from a web portal and store it" automation: retries with backoff, one failure never stops the queue, errors are recorded per item, results go to a swappable destination. Everything runs against a fictitious local portal; no real system, credential or data is involved.

Amostra de uma automação que consulta o status de uma fila de itens em um portal web e grava o resultado. É uma versão simplificada, escrita do zero, inspirada em automações de coleta que construí. **Todo o conteúdo é fictício**: o portal, os números e os dados.

## O que a amostra mostra

- **Retentativas com espera crescente** para falhas temporárias do portal (o item `A-003` responde 503 duas vezes e funciona na terceira).
- **Uma falha não derruba a fila**: página diferente do esperado (`A-004`) e item inexistente (`A-005`) viram um resultado com o motivo do erro.
- **Destino trocável**: a interface `Destino` grava em JSON; no uso real, pode ser uma planilha, um banco ou uma API.
- **Logs em linhas de JSON**, fáceis de filtrar e de ler em uma execução agendada.
- **Execução agendada** com GitHub Actions (`.github/workflows/sync-demo.yml`) e testes automáticos (`ci.yml`).

## Como rodar

Python 3.11 ou mais novo.

```bash
pip install -r requirements.txt
python -m pytest                              # 8 testes, sem rede externa
PYTHONPATH=src python -m status_sync --demo   # sobe o portal fictício e coleta a fila de data/fila.json
```

No PowerShell: `$env:PYTHONPATH="src"; python -m status_sync --demo`. O resultado fica em `data/resultados.json`.

## Estrutura

```
src/status_sync/
  portal.py       cliente HTTP com retentativas
  parser.py       lê a página e valida a estrutura
  sync.py         percorre a fila, isola falhas e grava no destino
  fake_portal.py  portal fictício usado na demonstração e nos testes
portal_fake/      páginas HTML inventadas
data/fila.json    fila de exemplo
tests/            parser, portal (retentativas) e fluxo completo
```

## Limites

É uma amostra de arquitetura, não uma ferramenta pronta. Não acessa nenhum site real, não resolve captchas e não usa credenciais.
