from __future__ import annotations

from datetime import datetime, timezone
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

from .enums import (
    DecisaoAprovacao, EstadoAprovacao, EstadoExecucaoWorkflow, EstadoOperacao, EstadoPendencia, EstadoPedido,
    EstadoTentativa, EtapaAuditoria, ResultadoConsulta, ResultadoSemantico,
    SistemaExterno, SituacaoPublica, TipoOperacao, TipoPendencia, TipoPedido,
    ResultadoValidacao, TipoProblemaValidacao,
)
from .exceptions import (
    InvarianteViolada, PendenciaIncompativel, PendenciaJaConsumida,
    PlanoInconsistente, PedidoInvalido,
)
from .value_objects import (
    ChaveIdempotencia, Email, EmailCorporativo, EventoId, IdentidadeAcesso,
    OperacaoId, PedidoId, PendenciaId, ReferenciaExterna, SessionId, TentativaId,
)


def agora_utc() -> datetime:
    return datetime.now(timezone.utc)


class ModeloDominio(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class PedidoInterpretado(ModeloDominio):
    """Saída segura do agente: somente fatos linguísticos, sem autorização."""

    tipo: TipoPedido | None = None
    pessoa: str | None = Field(default=None, min_length=1)
    time: str | None = Field(default=None, min_length=1)
    cargo: str | None = Field(default=None, min_length=1)
    nivel: str | None = Field(default=None, min_length=1)


class Time(ModeloDominio):
    id: str
    nome: str
    gestor_id: str | None = None
    gestor_nome: str | None = None
    gestor_email: str | None = None


class Cargo(ModeloDominio):
    id: str
    nome: str
    niveis: tuple[str, ...] = ()


class CatalogoCargos(ModeloDominio):
    cargos: tuple[Cargo, ...] = ()
    niveis: tuple[str, ...] = ()


class Colaborador(ModeloDominio):
    id: str
    nome: str
    email: Email | None = None
    time_id: str | None = None
    cargo_id: str | None = None
    nivel: str | None = None
    gestor_id: str | None = None


class Perfil(ModeloDominio):
    colaborador: Colaborador
    time: Time
    cargo: Cargo
    nivel: str


class PedidoAdmissaoValidado(ModeloDominio):
    tipo: Literal[TipoPedido.ADMISSAO] = TipoPedido.ADMISSAO
    colaborador: Colaborador
    time: Time
    cargo: Cargo
    nivel: str


class PedidoDesligamentoValidado(ModeloDominio):
    tipo: Literal[TipoPedido.DESLIGAMENTO] = TipoPedido.DESLIGAMENTO
    colaborador: Colaborador

    @model_validator(mode="after")
    def exigir_identidade(self) -> "PedidoDesligamentoValidado":
        if not self.colaborador.id or not self.colaborador.email:
            raise ValueError("desligamento exige colaborador identificado pelo diretório")
        return self


PedidoValidado = Annotated[
    PedidoAdmissaoValidado | PedidoDesligamentoValidado,
    Field(discriminator="tipo"),
]


class ProblemaValidacao(ModeloDominio):
    campo: str
    tipo: TipoProblemaValidacao
    mensagem: str
    valor_informado: str | None = None
    informacao_necessaria: str | None = None


class ResultadoValidacaoPedido(ModeloDominio):
    """Resultado determinístico; a saída do agente nunca é autorização."""

    resultado: ResultadoValidacao
    pedido_interpretado: PedidoInterpretado
    informacoes_confirmadas: dict[str, str] = Field(default_factory=dict)
    problemas: tuple[ProblemaValidacao, ...] = ()
    pedido_validado: PedidoValidado | None = None

    @model_validator(mode="after")
    def validar_barreira(self) -> "ResultadoValidacaoPedido":
        if self.resultado == ResultadoValidacao.VALIDADO:
            if self.pedido_validado is None or self.problemas:
                raise ValueError("resultado validado exige pedido sem problemas")
        elif self.pedido_validado is not None:
            raise ValueError("pedido validado não pode existir com resultado pendente")
        return self


class RecursoAcesso(ModeloDominio):
    sistema: SistemaExterno
    recurso: str = Field(min_length=1)
    colaborador_id: str = Field(min_length=1)
    sensivel: bool = False
    origem_politica: str | None = None
    identificador_externo: str | None = None

    @property
    def identidade(self) -> IdentidadeAcesso:
        return IdentidadeAcesso(
            sistema=self.sistema.value,
            recurso=self.recurso,
            colaborador_id=self.colaborador_id,
        )


class RecursoPolitica(ModeloDominio):
    """Recurso abstrato da política, ainda sem colaborador associado."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    sistema: SistemaExterno
    recurso: str = Field(min_length=1)

    @property
    def chave(self) -> tuple[str, str]:
        return self.sistema.value, self.recurso


class PlanoAcessos(ModeloDominio):
    model_config = ConfigDict(frozen=True, extra="forbid")
    pedido_id: PedidoId
    colaborador_id: str
    nao_sensiveis: tuple[RecursoAcesso, ...] = ()
    sensiveis: tuple[RecursoAcesso, ...] = ()
    politica_hash: str | None = None

    @model_validator(mode="after")
    def validar_consistencia(self) -> "PlanoAcessos":
        todos = self.nao_sensiveis + self.sensiveis
        chaves = [r.identidade.chave for r in todos]
        if len(chaves) != len(set(chaves)):
            raise PlanoInconsistente("acesso lógico duplicado no plano")
        if any(r.sensivel for r in self.nao_sensiveis):
            raise PlanoInconsistente("recurso sensível em conjunto não sensível")
        if any(not r.sensivel for r in self.sensiveis):
            raise PlanoInconsistente("recurso não sensível em conjunto sensível")
        if any(r.colaborador_id != self.colaborador_id for r in todos):
            raise PlanoInconsistente("recurso pertence a outro colaborador")
        return self

    @property
    def todos(self) -> tuple[RecursoAcesso, ...]:
        return self.nao_sensiveis + self.sensiveis

    @property
    def chaves_sensiveis(self) -> frozenset[str]:
        return frozenset(r.identidade.chave for r in self.sensiveis)


class PoliticaAcessos(ModeloDominio):
    model_config = ConfigDict(frozen=True, extra="forbid")
    todos: tuple[RecursoPolitica, ...] = ()
    por_time: dict[str, tuple[RecursoPolitica, ...]] = Field(default_factory=dict)
    por_nivel: dict[str, tuple[RecursoPolitica, ...]] = Field(default_factory=dict)
    sensiveis: tuple[RecursoPolitica, ...] = ()


class TentativaOperacao(ModeloDominio):
    tentativa_id: TentativaId
    numero: int = Field(ge=1)
    iniciada_em: datetime
    finalizada_em: datetime | None = None
    estado: EstadoTentativa = EstadoTentativa.INICIADA
    resultado: ResultadoSemantico | None = None
    detalhe: str | None = None


class ResultadoOperacao(ModeloDominio):
    sistema: SistemaExterno
    operacao_id: OperacaoId
    recurso: RecursoAcesso
    semantico: ResultadoSemantico
    codigo_http: int | None = Field(default=None, ge=100, le=599)
    identificador_externo: str | None = None
    iniciou_em: datetime
    terminou_em: datetime | None = None
    detalhe: str | None = None
    requer_reconciliacao: bool = False
    timeout_local: bool = False

    @model_validator(mode="after")
    def ambiguidade_explicita(self) -> "ResultadoOperacao":
        if self.semantico == ResultadoSemantico.RESULTADO_AMBIGUO and not self.requer_reconciliacao:
            raise ValueError("resultado ambíguo exige reconciliação")
        return self


class OperacaoAcesso(ModeloDominio):
    operacao_id: OperacaoId
    pedido_id: PedidoId
    tipo: TipoOperacao
    sistema: SistemaExterno
    recurso: RecursoAcesso
    estado: EstadoOperacao = EstadoOperacao.PLANEJADA
    chave_idempotencia: ChaveIdempotencia
    criada_em: datetime
    tentativas: tuple[TentativaOperacao, ...] = ()
    resultado: ResultadoOperacao | None = None
    identificador_externo: str | None = None

    @model_validator(mode="after")
    def validar_recurso(self) -> "OperacaoAcesso":
        if self.recurso.sistema != self.sistema:
            raise ValueError("sistema da operação diverge do recurso")
        return self


class PendenciaBase(ModeloDominio):
    pendencia_id: PendenciaId
    pedido_id: PedidoId
    mensagem: str
    criada_em: datetime
    estado: EstadoPendencia = EstadoPendencia.AGUARDANDO_RESPOSTA
    adk_interrupt_id: str | None = None
    adk_session_id: str | None = None

    def consumir(self) -> None:
        if self.estado == EstadoPendencia.CONSUMIDA:
            raise PendenciaJaConsumida("pendência já consumida")
        self.estado = EstadoPendencia.CONSUMIDA


class PendenciaDadoFaltante(PendenciaBase):
    tipo: Literal[TipoPendencia.DADO_FALTANTE] = TipoPendencia.DADO_FALTANTE
    campo: str


class PendenciaAprovacao(PendenciaBase):
    tipo: Literal[TipoPendencia.APROVACAO] = TipoPendencia.APROVACAO
    gestor_id: str
    gestor_nome: str
    recursos_sensiveis: tuple[RecursoAcesso, ...]

    @model_validator(mode="after")
    def exigir_sensiveis(self) -> "PendenciaAprovacao":
        if not self.recursos_sensiveis or any(not r.sensivel for r in self.recursos_sensiveis):
            raise ValueError("aprovação exige recursos sensíveis")
        return self


Pendencia = Annotated[PendenciaDadoFaltante | PendenciaAprovacao, Field(discriminator="tipo")]


class RespostaInformacao(ModeloDominio):
    pendencia_id: PendenciaId
    resposta: Literal["texto"] = "texto"
    texto: str = Field(min_length=1)
    recebida_em: datetime


class RespostaAprovacao(ModeloDominio):
    pendencia_id: PendenciaId
    aprovado: StrictBool
    recebida_em: datetime


class DecisaoGestor(ModeloDominio):
    pedido_id: PedidoId
    pendencia_id: PendenciaId
    gestor_id: str
    decisao: DecisaoAprovacao
    recursos_sensiveis: tuple[IdentidadeAcesso, ...]
    decidida_em: datetime
    estado: EstadoAprovacao = EstadoAprovacao.PENDENTE


class ReferenciaExecucaoWorkflow(ModeloDominio):
    """Checkpoint serializável que correlaciona negócio e execução ADK."""

    pedido_id: PedidoId
    app_name: str = Field(min_length=1)
    user_id: str = Field(min_length=1)
    session_id: SessionId
    workflow_name: str = Field(min_length=1)
    estado: EstadoExecucaoWorkflow = EstadoExecucaoWorkflow.EXECUTANDO
    interrupt_id: str | None = None
    invocation_id: str | None = None
    node_name: str | None = None
    atualizado_em: datetime


class ResultadosPedido(ModeloDominio):
    criados: tuple[ResultadoOperacao, ...] = ()
    revogados: tuple[ResultadoOperacao, ...] = ()


class EventoAuditoria(ModeloDominio):
    evento_id: EventoId
    pedido_id: PedidoId
    ocorrido_em: datetime
    sequencia: int = Field(ge=0)
    etapa: EtapaAuditoria
    tipo: str
    detalhe: str
    fonte: str = "dominio"
    session_id: SessionId | None = None
    execution_id: str | None = None
    invocation_id: str | None = None
    correlation_id: str | None = None
    causation_id: str | None = None
    node_id: str | None = None
    branch_id: str | None = None
    pendencia_id: PendenciaId | None = None
    sistema: SistemaExterno | None = None
    operacao_id: OperacaoId | None = None
    tentativa_id: TentativaId | None = None
    tentativa: int | None = Field(default=None, ge=1)
    resultado: ResultadoSemantico | None = None


class Pedido(ModeloDominio):
    pedido_id: PedidoId
    texto_original: str = Field(min_length=1)
    pedido_estruturado: PedidoInterpretado | None = None
    pedido_validado: PedidoValidado | None = None
    estado: EstadoPedido = EstadoPedido.RECEBIDO
    pendencia: Pendencia | None = None
    session_id: SessionId | None = None
    plano_acessos: PlanoAcessos | None = None
    acessos_criados: tuple[ResultadoOperacao, ...] = ()
    acessos_revogados: tuple[ResultadoOperacao, ...] = ()
    criado_em: datetime
    atualizado_em: datetime
    concluido_em: datetime | None = None
    operacoes_obrigatorias_pendentes: int = Field(default=0, ge=0)

    @property
    def situacao(self) -> SituacaoPublica:
        if self.estado in {EstadoPedido.AGUARDANDO_INFORMACOES, EstadoPedido.AGUARDANDO_APROVACAO}:
            return SituacaoPublica.AGUARDANDO_RESPOSTA
        if self.estado == EstadoPedido.CONCLUIDO:
            return SituacaoPublica.CONCLUIDO
        if self.estado == EstadoPedido.FALHOU:
            return SituacaoPublica.FALHOU
        return SituacaoPublica.AGUARDANDO_RESPOSTA

    def validar_para_execucao(self) -> None:
        if self.pedido_validado is None or self.plano_acessos is None:
            raise PedidoInvalido("pedido não validado para execução")

    def concluir(self, quando: datetime | None = None) -> None:
        if self.pendencia is not None and self.pendencia.estado != EstadoPendencia.CONSUMIDA:
            raise InvarianteViolada("pedido possui pendência ativa")
        if self.operacoes_obrigatorias_pendentes:
            raise InvarianteViolada("há operações obrigatórias não resolvidas")
        if self.estado == EstadoPedido.CONCLUIDO:
            raise InvarianteViolada("pedido concluído não pode ser reaberto")
        self.estado = EstadoPedido.CONCLUIDO
        self.concluido_em = quando or agora_utc()
        self.atualizado_em = self.concluido_em

    def falhar(self, quando: datetime | None = None) -> None:
        if self.estado == EstadoPedido.CONCLUIDO:
            raise InvarianteViolada("pedido concluído não pode falhar")
        self.estado = EstadoPedido.FALHOU
        self.atualizado_em = quando or agora_utc()


class EstadoWorkflow(ModeloDominio):
    pedido_id: PedidoId
    session_id: SessionId | None = None
    pedido_estruturado: PedidoInterpretado | None = None
    dados_confirmados: dict[str, str] = Field(default_factory=dict)
    plano_acessos: PlanoAcessos | None = None
    pendencia_ativa: Pendencia | None = None
    decisao_humana: DecisaoGestor | None = None
    resultados_ramos: dict[str, list[ResultadoOperacao]] = Field(default_factory=dict)
    operacoes_concluidas: list[OperacaoId] = Field(default_factory=list)
