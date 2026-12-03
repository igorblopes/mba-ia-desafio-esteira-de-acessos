"""Cenários de durabilidade e atomicidade do Passo 7."""
from __future__ import annotations

import asyncio
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from esteira_acessos.domain.enums import (
    EstadoPedido, ResultadoSemantico, SistemaExterno, TipoOperacao, TipoPedido,
)
from esteira_acessos.domain.models import (
    Cargo, Colaborador, EventoAuditoria, OperacaoAcesso, Pedido,
    PedidoAdmissaoValidado, PedidoInterpretado, PendenciaDadoFaltante,
    PlanoAcessos, RecursoAcesso, RespostaInformacao, ResultadoOperacao,
    Time, agora_utc,
)
from esteira_acessos.infrastructure.persistence import (
    AuditoriaSqliteRepository, Database, DatabaseSettings, DecisaoSqliteRepository,
    OperacaoSqliteRepository, PedidoSqliteRepository, PendenciaSqliteRepository,
    PlanoSqliteRepository, SessaoPedidoSqliteRepository, create_adk_session_service,
)


async def main() -> None:
    path = Path(tempfile.gettempdir()) / "nimbus-passo7-validation.sqlite3"
    if path.exists():
        path.unlink()
    database = Database(DatabaseSettings(path=path))
    database.initialize()
    database.initialize()

    now = agora_utc()
    person = Colaborador(id="colab-p7", nome="Tiago Silva", email="tiago.silva@nimbus.dev")
    pedido = Pedido(pedido_id="pedido-p7", texto_original="Admissão de Tiago", criado_em=now, atualizado_em=now)
    pedidos = PedidoSqliteRepository(database)
    await pedidos.salvar(pedido)
    pedido.pedido_estruturado = PedidoInterpretado(tipo=TipoPedido.ADMISSAO, pessoa=person.nome, time="Risco", cargo="engenharia", nivel="pleno")
    pedido.pedido_validado = PedidoAdmissaoValidado(
        colaborador=person, time=Time(id="risco", nome="Risco"),
        cargo=Cargo(id="eng", nome="Engenharia"), nivel="pleno",
    )
    await pedidos.salvar(pedido)
    assert (await pedidos.obter("pedido-p7")).pedido_estruturado is not None

    pendencia = PendenciaDadoFaltante(
        pendencia_id="pend-p7", pedido_id="pedido-p7", mensagem="Informe o time",
        campo="time", criada_em=now,
    )
    pendencias = PendenciaSqliteRepository(database)
    await pendencias.salvar(pendencia)
    resposta = RespostaInformacao(pendencia_id="pend-p7", texto="Risco", recebida_em=now)
    resultados = await asyncio.gather(
        pendencias.consumir_atomica("pend-p7", resposta),
        pendencias.consumir_atomica("pend-p7", resposta),
    )
    assert sorted(resultados) == [False, True]
    assert await pendencias.resposta_registrada("pend-p7")

    recurso = RecursoAcesso(sistema=SistemaExterno.EMAIL, recurso="conta", colaborador_id=person.id)
    plano = PlanoAcessos(pedido_id="pedido-p7", colaborador_id=person.id, nao_sensiveis=(recurso,))
    planos = PlanoSqliteRepository(database)
    await planos.salvar(plano)
    assert (await planos.obter("pedido-p7")).todos[0].identidade == recurso.identidade

    operacao = OperacaoAcesso(
        operacao_id="op-p7", pedido_id="pedido-p7", tipo=TipoOperacao.CONCEDER,
        sistema=SistemaExterno.EMAIL, recurso=recurso, chave_idempotencia="idem-p7", criada_em=now,
    )
    operacoes = OperacaoSqliteRepository(database)
    await operacoes.salvar(operacao)
    resultado = ResultadoOperacao(
        sistema=SistemaExterno.EMAIL, operacao_id="op-p7", recurso=recurso,
        semantico=ResultadoSemantico.CRIADO, iniciou_em=now,
    )
    await operacoes.registrar_resultado(resultado)
    assert (await operacoes.obter("op-p7")).operacao_id == "op-p7"

    auditoria = AuditoriaSqliteRepository(database)
    await auditoria.registrar(EventoAuditoria(
        evento_id="evt-p7-1", pedido_id="pedido-p7", ocorrido_em=now,
        sequencia=1, etapa="recebimento", tipo="pedido_recebido", detalhe="sanitizado",
    ))
    assert len(await auditoria.listar_por_pedido("pedido-p7")) == 1

    sessions = SessaoPedidoSqliteRepository(database)
    await sessions.associar("pedido-p7", "sess-p7", "esteira", "rh")
    assert (await sessions.obter_por_pedido("pedido-p7"))["session_id"] == "sess-p7"

    # O serviço nativo ADK usa o mesmo arquivo e sobrevive à criação de uma nova instância.
    adk = create_adk_session_service(database)
    created = await adk.create_session(app_name="esteira", user_id="rh", session_id="sess-adk-p7", state={"marker": "durable"})
    recovered = create_adk_session_service(database)
    loaded = await recovered.get_session(app_name="esteira", user_id="rh", session_id=created.id)
    assert loaded is not None and loaded.state["marker"] == "durable"

    print(json.dumps({
        "status": "VALIDADO",
        "database": str(path),
        "atomic_pending_consumption": resultados,
        "request_recovered": True,
        "session_recovered": True,
        "audit_recovered": True,
    }))


if __name__ == "__main__":
    asyncio.run(main())
