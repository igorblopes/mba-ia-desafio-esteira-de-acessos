from __future__ import annotations

from ...domain.enums import EstadoPedido
from ...domain.models import Pedido
from ...domain.state_machine import transicionar
from ...domain.value_objects import PedidoId
from .database import Database, iso
from .errors import ConcurrencyConflict


class PedidoStateManager:
    """Aplica uma transição de domínio e a grava atomically no mesmo SQLite."""

    def __init__(self, database: Database):
        self.database = database

    async def transicionar(self, pedido_id: PedidoId, destino: EstadoPedido) -> Pedido:
        with self.database.transaction() as connection:
            row = connection.execute(
                "SELECT payload_json, version FROM pedidos WHERE pedido_id=?", (pedido_id,)
            ).fetchone()
            if row is None:
                raise LookupError(f"pedido não encontrado: {pedido_id}")
            pedido = Pedido.model_validate_json(row["payload_json"])
            transicionar(pedido, destino)
            updated = connection.execute(
                """UPDATE pedidos SET estado=?, payload_json=?, version=version+1,
                atualizado_em=?, concluido_em=? WHERE pedido_id=? AND version=?""",
                (
                    pedido.estado.value, pedido.model_dump_json(), iso(pedido.atualizado_em),
                    iso(pedido.concluido_em) if pedido.concluido_em else None,
                    pedido_id, row["version"],
                ),
            ).rowcount
            if updated != 1:
                raise ConcurrencyConflict("transição perdeu a concorrência")
            return pedido
