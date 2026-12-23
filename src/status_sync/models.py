from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Item:
    """Um item da fila a consultar no portal."""

    id: str
    numero: str
    ano: int


@dataclass(frozen=True)
class Resultado:
    """O que a coleta devolve para cada item: um status ou o motivo da falha."""

    item_id: str
    status: str | None = None
    proxima_data: str | None = None
    erro: str | None = None

    @property
    def ok(self) -> bool:
        return self.erro is None

    def to_dict(self) -> dict:
        return asdict(self)
