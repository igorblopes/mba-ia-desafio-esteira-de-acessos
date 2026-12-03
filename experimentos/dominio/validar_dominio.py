"""Validações em memória do Passo 6; não inicializa ADK, API ou infraestrutura."""
from datetime import datetime, timezone
import json

from esteira_acessos.api.schemas import PedidoEstadoResponse
from esteira_acessos.domain.enums import EstadoPedido, EstadoPendencia, ResultadoSemantico, SistemaExterno, TipoOperacao, TipoPedido
from esteira_acessos.domain.exceptions import InvarianteViolada, TransicaoInvalida
from esteira_acessos.domain.models import (
    Cargo, Colaborador, OperacaoAcesso, Pedido, PedidoAdmissaoValidado,
    PedidoDesligamentoValidado, PedidoInterpretado, PendenciaAprovacao,
    PendenciaDadoFaltante, PlanoAcessos, RecursoAcesso, ResultadoOperacao,
    TentativaOperacao, Time,
)
from esteira_acessos.domain.state_machine import transicionar
from esteira_acessos.domain.value_objects import IdentidadeAcesso

AGORA = datetime.now(timezone.utc)

def colaborador() -> Colaborador:
    return Colaborador(id="colab-1", nome="João Antônio da Silva", email="joao.silva@nimbus.dev")

def pedido() -> Pedido:
    return Pedido(pedido_id="ped-1", texto_original="Admissão de João", criado_em=AGORA, atualizado_em=AGORA)

def plano(pedido_id="ped-1") -> PlanoAcessos:
    return PlanoAcessos(
        pedido_id=pedido_id,
        colaborador_id="colab-1",
        nao_sensiveis=(RecursoAcesso(sistema=SistemaExterno.EMAIL, recurso="conta", colaborador_id="colab-1"),),
        sensiveis=(RecursoAcesso(sistema=SistemaExterno.NUVEM, recurso="role:analista", colaborador_id="colab-1", sensivel=True),),
    )

def resultado(ambiguous=False) -> ResultadoOperacao:
    return ResultadoOperacao(
        sistema=SistemaExterno.NUVEM, operacao_id="op-1", recurso=plano().sensiveis[0],
        semantico=ResultadoSemantico.RESULTADO_AMBIGUO if ambiguous else ResultadoSemantico.CRIADO,
        iniciou_em=AGORA, requer_reconciliacao=ambiguous,
    )

def main() -> None:
    assert PedidoInterpretado(tipo=TipoPedido.ADMISSAO, pessoa="Carla", time="Risco").cargo is None
    validado = PedidoAdmissaoValidado(
        colaborador=colaborador(), time=Time(id="risco", nome="Risco"),
        cargo=Cargo(id="eng", nome="engenheira"), nivel="pleno",
    )
    p = pedido()
    p.pedido_estruturado = PedidoInterpretado(tipo=TipoPedido.ADMISSAO, pessoa=colaborador().nome)
    p.pedido_validado = validado
    p.plano_acessos = plano()
    transicionar(p, EstadoPedido.INTERPRETANDO)
    transicionar(p, EstadoPedido.VALIDANDO)
    transicionar(p, EstadoPedido.VALIDADO)
    transicionar(p, EstadoPedido.PROVISIONANDO)
    faltante = PendenciaDadoFaltante(pendencia_id="pen-1", pedido_id=p.pedido_id, mensagem="Informe o time", campo="time", criada_em=AGORA)
    p.pendencia = faltante
    p.estado = EstadoPedido.AGUARDANDO_INFORMACOES
    assert p.situacao.value == "aguardando_resposta"
    aprovacao = PendenciaAprovacao(
        pendencia_id="pen-2", pedido_id=p.pedido_id, mensagem="Aprove", gestor_id="g-1",
        gestor_nome="Gestor", recursos_sensiveis=plano().sensiveis, criada_em=AGORA,
    )
    aprovacao.consumir()
    assert aprovacao.estado == EstadoPendencia.CONSUMIDA
    try:
        aprovacao.consumir()
    except Exception:
        pass
    else:
        raise AssertionError("pendência consumida foi aceita novamente")
    op = OperacaoAcesso(
        operacao_id="op-1", pedido_id=p.pedido_id, tipo=TipoOperacao.CONCEDER,
        sistema=SistemaExterno.NUVEM, recurso=plano().sensiveis[0],
        chave_idempotencia="idem-op-1", criada_em=AGORA,
        tentativas=(TentativaOperacao(tentativa_id="t-1", numero=1, iniciada_em=AGORA),),
    )
    assert op.operacao_id == "op-1"
    assert resultado(True).requer_reconciliacao
    assert IdentidadeAcesso(sistema="chat", recurso="engenharia", colaborador_id="a") != IdentidadeAcesso(sistema="chat", recurso="engenharia", colaborador_id="b")
    assert PedidoDesligamentoValidado(colaborador=colaborador()).tipo == TipoPedido.DESLIGAMENTO
    try:
        transicionar(p, EstadoPedido.CONCLUIDO)
    except TransicaoInvalida:
        pass
    else:
        raise AssertionError("transição inválida aceita")
    restored = PlanoAcessos.model_validate_json(plano().model_dump_json())
    assert restored == plano()
    public = PedidoEstadoResponse(pedido_id="ped-1", situacao=p.situacao, pendencia=None, pedido=None, acessos={"criados": [], "revogados": []})
    assert set(public.model_dump()) == {"pedido_id", "situacao", "pendencia", "pedido", "acessos"}
    try:
        p.concluir()
    except InvarianteViolada:
        pass
    else:
        raise AssertionError("conclusão prematura aceita")
    print(json.dumps({"status": "VALIDADO", "cenarios": 16, "roundtrip": True}))

if __name__ == "__main__":
    main()
