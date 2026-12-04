from __future__ import annotations

import asyncio
import json

from esteira_acessos.application.validation import PedidoValidator
from esteira_acessos.domain.enums import ResultadoConsulta, TipoPedido
from esteira_acessos.domain.models import Cargo, CatalogoCargos, Colaborador, PedidoInterpretado, Time


class DiretorioControlado:
    """Dublê explícito do contrato; não lê dados nem chama sistemas de escrita."""

    async def listar_times(self):
        return (Time(id="dados", nome="Dados"), Time(id="plataforma", nome="Plataforma"))

    async def consultar_time(self, identificador):
        if identificador.casefold() == "dados":
            return ResultadoConsulta.ENCONTRADO, Time(id="dados", nome="Dados")
        return ResultadoConsulta.INEXISTENTE, None

    async def listar_cargos(self):
        return CatalogoCargos(
            cargos=(Cargo(id="analista-de-produto", nome="Analista de produto"),
                    Cargo(id="engenheiro-de-software", nome="Engenheiro de software")),
            niveis=("junior", "pleno", "senior"),
        )

    async def consultar_colaborador(self, identificador):
        if identificador.casefold() in {"marcos vieira", "marcos.vieira@nimbus.dev"}:
            return ResultadoConsulta.ENCONTRADO, Colaborador(
                id="c1", nome="Marcos Vieira", email="marcos.vieira@nimbus.dev",
                time_id="pagamentos", cargo_id="engenheiro-de-software", nivel="senior",
            )
        return ResultadoConsulta.INEXISTENTE, None

    async def consultar_gestor(self, time_id):
        return ResultadoConsulta.INEXISTENTE, None


async def main() -> None:
    validator = PedidoValidator(DiretorioControlado())
    cases = {
        "carla": PedidoInterpretado(tipo=TipoPedido.ADMISSAO, pessoa="Carla Mendes", time="Dados", cargo="engenheiro de software", nivel="sênior"),
        "rodrigo_sem_time": PedidoInterpretado(tipo=TipoPedido.ADMISSAO, pessoa="Rodrigo Salles", cargo="analista de produto", nivel="pleno"),
        "juridico": PedidoInterpretado(tipo=TipoPedido.ADMISSAO, pessoa="Rodrigo Salles", time="Jurídico", cargo="analista de produto", nivel="pleno"),
        "marcos": PedidoInterpretado(tipo=TipoPedido.DESLIGAMENTO, pessoa="Marcos Vieira"),
        "inexistente": PedidoInterpretado(tipo=TipoPedido.DESLIGAMENTO, pessoa="Pessoa Inexistente"),
    }
    observed = {}
    for name, pedido in cases.items():
        result = await validator.validar(pedido)
        observed[name] = {
            "resultado": result.resultado.value,
            "problemas": [{"campo": p.campo, "tipo": p.tipo.value} for p in result.problemas],
            "pedido_validado": result.pedido_validado is not None,
        }
    print(json.dumps(observed, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    asyncio.run(main())
