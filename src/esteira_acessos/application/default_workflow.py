from __future__ import annotations

import asyncio
import logging
import re
from datetime import datetime, timezone
from typing import Any

from google.adk.agents.context import Context
from google.adk.events import RequestInput

from ..agents.service import InterpretationService
from ..application.approval import ApprovalService
from ..application.clarification.questions import construir_pergunta, criar_pendencia
from ..application.execution import ADKWorkflowExecution, DurableExecutionService
from ..application.offboarding import OffboardingInput, OffboardingService
from ..application.policy import PolicyLoader
from ..application.provisioning import (
    DeterministicProvisioningService, ProvisioningInput, ProvisioningWorkflowResult,
    consolidar_resultados,
)
from ..application.resilience import (
    ChatResilientStrategy, CloudResilientStrategy, EmailResilientStrategy,
    GitHubResilientStrategy, ResilientOperationExecutor,
)
from ..application.validation import PedidoValidator
from ..domain.enums import (
    DecisaoAprovacao, EstadoPendencia, EstadoPedido, EtapaAuditoria,
    ResultadoValidacao, SistemaExterno,
)
from ..domain.models import (
    DecisaoGestor, Pedido, PedidoAdmissaoValidado, PedidoDesligamentoValidado,
    PedidoInterpretado, PendenciaAprovacao, PendenciaDadoFaltante,
    ResultadoValidacaoPedido,
)
from ..domain.policy_engine import PolicyEngine
from ..domain.state_machine import transicionar
from ..infrastructure.http.chat import ChatHttpAdapter
from ..infrastructure.http.cloud import CloudHttpAdapter
from ..infrastructure.http.email import EmailHttpAdapter
from ..infrastructure.http.github import GitHubHttpAdapter
from ..infrastructure.mcp.client import NimbusMcpClient
from ..infrastructure.mcp.directory import DiretorioMcpAdapter
from ..infrastructure.persistence.database import Database
from ..infrastructure.persistence.repositories import (
    AuditoriaSqliteRepository, DecisaoSqliteRepository, OperacaoSqliteRepository,
    PedidoSqliteRepository, PendenciaSqliteRepository, PlanoSqliteRepository,
    SessaoPedidoSqliteRepository, WorkflowExecutionSqliteRepository,
    create_adk_session_service,
)
from ..workflows.main_graph import (
    MainExecutionResult, MainInterpretationContext, MainValidationContext,
    MainWorkflowDependencies, MainWorkflowInput, create_main_workflow,
)
from ..workflows.offboarding_nodes import create_offboarding_workflow
from ..workflows.provisioning_graph import create_parallel_provisioning_workflow
from .audit import AuditEventDraft, AuditService


logger = logging.getLogger(__name__)


class DefaultWorkflowServices:
    """Dependências de aplicação invocadas pelos nós determinísticos do ADK."""

    def __init__(self, database: Database, audit: AuditService):
        self.database = database
        self.audit = audit
        self.pedidos = PedidoSqliteRepository(database)
        self.pendencias = PendenciaSqliteRepository(database)
        self.planos = PlanoSqliteRepository(database)
        self.decisoes = DecisaoSqliteRepository(database)

        self.directory = DiretorioMcpAdapter(NimbusMcpClient())
        self.policy = PolicyLoader().carregar()
        self.policy_engine = PolicyEngine(self.policy.policy)

        self.session_service = create_adk_session_service(database)
        self.interpreter = InterpretationService(
            session_service=self.session_service, audit=audit,
        )
        self.validator = PedidoValidator(self.directory, audit=audit)

        adapters = {
            SistemaExterno.EMAIL: EmailHttpAdapter(),
            SistemaExterno.GITHUB: GitHubHttpAdapter(),
            SistemaExterno.CHAT: ChatHttpAdapter(),
            SistemaExterno.NUVEM: CloudHttpAdapter(),
        }
        resilient = ResilientOperationExecutor(
            OperacaoSqliteRepository(database), audit=audit,
        )
        strategies = {
            SistemaExterno.EMAIL: EmailResilientStrategy(adapters[SistemaExterno.EMAIL], resilient),
            SistemaExterno.GITHUB: GitHubResilientStrategy(adapters[SistemaExterno.GITHUB], resilient),
            SistemaExterno.CHAT: ChatResilientStrategy(adapters[SistemaExterno.CHAT], resilient),
            SistemaExterno.NUVEM: CloudResilientStrategy(adapters[SistemaExterno.NUVEM], resilient),
        }
        self.provisioning = DeterministicProvisioningService(
            strategies, decision_repository=self.decisoes,
        )
        self.approvals = ApprovalService(self.pendencias)
        self.offboarding = OffboardingService(adapters, strategies)
        self.provisioning_workflow = create_parallel_provisioning_workflow(self.provisioning)
        self.sensitive_provisioning_workflow = create_parallel_provisioning_workflow(
            self.provisioning, name="grafo_provisionamento_sensiveis",
        )
        self.offboarding_workflow = create_offboarding_workflow(self.offboarding)
        self.revocation_catalog = self.offboarding.construir_catalogo(
            self.policy_engine, self.policy.content_hash,
        )

    async def registrar_interpretacao(
        self, entrada: MainWorkflowInput, pedido_interpretado: PedidoInterpretado,
    ) -> None:
        pedido = await self._pedido(entrada.pedido_id)
        if pedido.estado == EstadoPedido.RECEBIDO:
            self._transition(pedido, EstadoPedido.INTERPRETANDO)
        pedido.pedido_estruturado = pedido_interpretado
        pedido.session_id = entrada.session_id
        await self._save(pedido)

    async def registrar_validacao(self, context: MainValidationContext) -> None:
        pedido = await self._pedido(context.entrada.pedido_id)
        if pedido.estado == EstadoPedido.INTERPRETANDO:
            self._transition(pedido, EstadoPedido.VALIDANDO)
        pedido.pedido_estruturado = context.pedido
        pedido.pedido_validado = context.validacao.pedido_validado
        await self._save(pedido)

    async def abrir_esclarecimento(self, context: MainValidationContext, message: str) -> None:
        pedido = await self._pedido(context.entrada.pedido_id)
        pending = criar_pendencia(
            pedido.pedido_id, context.validacao.problemas, context.pedido.pessoa,
        )
        await self.pendencias.salvar(pending)
        pedido.pedido_estruturado = context.pedido
        pedido.pedido_validado = None
        pedido.pendencia = pending.model_copy(update={"mensagem": message})
        self._transition(pedido, EstadoPedido.AGUARDANDO_INFORMACOES)
        await self._save(pedido)

    async def retomar_esclarecimento(
        self, context: MainValidationContext, resume_inputs: dict[str, Any],
    ) -> MainValidationContext | RequestInput:
        logger.debug("Retomando esclarecimento do pedido %s", context.entrada.pedido_id)
        pending, response = await self._resumed_input(context.entrada.pedido_id, resume_inputs)
        logger.debug("Pendência correlacionada ao interrupt recuperada")
        if not isinstance(pending, PendenciaDadoFaltante):
            raise ValueError("interrupt retomado não pertence a um esclarecimento")
        text = response.get("texto") if isinstance(response, dict) else None
        if not isinstance(text, str) or not text.strip():
            raise ValueError("resposta de esclarecimento deve conter texto")

        pedido = await self._pedido(context.entrada.pedido_id)
        previous = pedido.pedido_estruturado or context.pedido
        pedido.pendencia = pending.model_copy(update={"estado": EstadoPendencia.CONSUMIDA})
        self._transition(pedido, EstadoPedido.VALIDANDO)
        answer = self._clarification_value(pending.campo, text)
        interpreted = previous.model_copy(update={pending.campo: answer})
        pedido.pedido_estruturado = interpreted
        validation = await self.validator.validar(
            interpreted,
            pedido_id=pedido.pedido_id,
            session_id=context.entrada.session_id,
        )
        logger.debug("Validação complementar concluída: %s", validation.resultado.value)
        updated_context = MainValidationContext(
            entrada=context.entrada, pedido=interpreted, validacao=validation,
        )
        pedido.pedido_validado = validation.pedido_validado

        if validation.resultado == ResultadoValidacao.VALIDADO:
            self._transition(pedido, EstadoPedido.VALIDADO)
            await self._save(pedido)
            return updated_context

        if self._can_ask(validation):
            next_pending = criar_pendencia(
                pedido.pedido_id, validation.problemas, interpreted.pessoa,
            )
            await self.pendencias.salvar(next_pending)
            pedido.pendencia = next_pending
            self._transition(pedido, EstadoPedido.AGUARDANDO_INFORMACOES)
            await self._save(pedido)
            return RequestInput(
                message=construir_pergunta(validation.problemas, interpreted.pessoa),
                responseSchema=self._text_response_schema(),
            )

        self._transition(pedido, EstadoPedido.FALHOU)
        await self._save(pedido)
        return updated_context

    async def executar_admissao(
        self, context: MainValidationContext, ctx: Context,
    ) -> RequestInput | MainExecutionResult:
        validated = context.validacao.pedido_validado
        if not isinstance(validated, PedidoAdmissaoValidado):
            raise ValueError("ramo de admissão exige pedido validado de admissão")
        pedido = await self._pedido(context.entrada.pedido_id)
        pedido.pedido_estruturado = context.pedido
        pedido.pedido_validado = validated
        self._transition(pedido, EstadoPedido.VALIDADO)

        plan = self.policy_engine.calcular(
            validated, pedido.pedido_id, self.policy.content_hash,
        )
        pedido.plano_acessos = plan
        await self.planos.salvar(plan)

        if plan.sensiveis:
            non_sensitive = plan.model_copy(update={"sensiveis": ()})
            self._transition(pedido, EstadoPedido.PROVISIONANDO)
            partial = await self._provision(pedido, non_sensitive, None, ctx)
            self._store_provisioning(pedido, partial)
            if not partial.admissao_elegivel_para_conclusao:
                self._transition(pedido, EstadoPedido.FALHOU)
                await self._save(pedido)
                return self._execution_result(pedido, partial)

            prepared = await self.approvals.preparar_via_diretorio(
                validated, plan, self.directory, session_id=context.entrada.session_id,
            )
            if prepared is None:
                raise ValueError("plano sensível não produziu pendência de aprovação")
            pedido.pendencia = prepared.pending
            self._transition(pedido, EstadoPedido.AGUARDANDO_APROVACAO)
            await self._save(pedido)
            return RequestInput(
                message=prepared.pending.mensagem,
                responseSchema={
                    "type": "OBJECT",
                    "properties": {"aprovado": {"type": "BOOLEAN"}},
                    "required": ["aprovado"],
                    "additionalProperties": False,
                },
            )

        self._transition(pedido, EstadoPedido.PROVISIONANDO)
        result = await self._provision(pedido, plan, None, ctx)
        self._store_provisioning(pedido, result)
        self._complete_admission(pedido, result.admissao_elegivel_para_conclusao)
        await self._save(pedido)
        return self._execution_result(pedido, result)

    async def retomar_admissao(
        self, context: MainValidationContext, resume_inputs: dict[str, Any], ctx: Context,
    ) -> MainExecutionResult:
        pending, response = await self._resumed_input(context.entrada.pedido_id, resume_inputs)
        if not isinstance(pending, PendenciaAprovacao):
            raise ValueError("interrupt retomado não pertence a uma aprovação")
        if not isinstance(response, dict) or not isinstance(response.get("aprovado"), bool):
            raise ValueError("resposta de aprovação deve conter booleano estrito")
        decision: DecisaoGestor | None = await self.decisoes.obter(pending.pendencia_id)
        if decision is None:
            raise ValueError("decisão humana não foi persistida antes da retomada")

        pedido = await self._pedido(context.entrada.pedido_id)
        pedido.pendencia = pending.model_copy(update={"estado": EstadoPendencia.CONSUMIDA})
        if decision.decisao == DecisaoAprovacao.RECUSADO:
            self._transition(pedido, EstadoPedido.PROVISIONANDO)
            self._transition(pedido, EstadoPedido.CONCLUIDO)
            await self._audit_approval(pedido.pedido_id, decision)
            await self._save(pedido)
            return self._execution_result(pedido, {"aprovado": False})

        plan = pedido.plano_acessos or await self.planos.obter(pedido.pedido_id)
        if plan is None:
            raise ValueError("plano de acessos não foi persistido")
        pedido.plano_acessos = plan
        self._transition(pedido, EstadoPedido.PROVISIONANDO)
        sensitive_only = plan.model_copy(update={"nao_sensiveis": ()})
        result = await self._provision(
            pedido, sensitive_only, decision, ctx, sensitive_phase=True,
        )
        self._store_provisioning(pedido, result)
        self._complete_admission(pedido, result.admissao_elegivel_para_conclusao)
        await self._audit_approval(pedido.pedido_id, decision)
        await self._save(pedido)
        return self._execution_result(pedido, result)

    async def executar_desligamento(
        self, context: MainValidationContext, ctx: Context,
    ) -> MainExecutionResult:
        validated = context.validacao.pedido_validado
        if not isinstance(validated, PedidoDesligamentoValidado):
            raise ValueError("ramo de desligamento exige pedido validado")
        pedido = await self._pedido(context.entrada.pedido_id)
        pedido.pedido_estruturado = context.pedido
        pedido.pedido_validado = validated
        self._transition(pedido, EstadoPedido.VALIDADO)
        self._transition(pedido, EstadoPedido.REVOGANDO)
        await self._save(pedido)

        entry = OffboardingInput(
            pedido_id=pedido.pedido_id,
            pedido=validated,
            catalogo=self.revocation_catalog,
        )
        result = await ctx.run_node(self.offboarding_workflow, node_input=entry)
        if not hasattr(result, "completo"):
            from ..application.offboarding import OffboardingWorkflowResult
            result = OffboardingWorkflowResult.model_validate(result)
        pedido.acessos_revogados = tuple(
            item.resultado for item in result.acessos_revogados
            if item.resultado is not None
        )
        self._transition(
            pedido,
            EstadoPedido.CONCLUIDO if result.completo else EstadoPedido.FALHOU,
        )
        await self._save(pedido)
        return self._execution_result(pedido, result)

    async def registrar_falha(self, context: MainValidationContext) -> None:
        pedido = await self._pedido(context.entrada.pedido_id)
        if pedido.estado == EstadoPedido.INTERPRETANDO:
            self._transition(pedido, EstadoPedido.VALIDANDO)
        if pedido.estado not in {EstadoPedido.FALHOU, EstadoPedido.CONCLUIDO}:
            self._transition(pedido, EstadoPedido.FALHOU)
        await self._save(pedido)

    async def projetar_resultado(self, pedido: Pedido, output: object | None, observation) -> Pedido:
        current = await self.pedidos.obter(pedido.pedido_id)
        if current is None:
            raise LookupError("pedido não encontrado após execução ADK")
        if observation.suspended:
            active = await self.pendencias.obter_ativa(pedido.pedido_id)
            if active is None:
                raise RuntimeError("workflow suspenso sem pendência ativa persistida")
            return current
        if current.estado not in {EstadoPedido.CONCLUIDO, EstadoPedido.FALHOU}:
            raise RuntimeError("workflow terminou sem concluir ou persistir uma pendência")
        return current

    async def _provision(
        self, pedido: Pedido, plan, decision: DecisaoGestor | None, ctx: Context,
        *, sensitive_phase: bool = False,
    ) -> ProvisioningWorkflowResult:
        validated = pedido.pedido_validado
        if not isinstance(validated, PedidoAdmissaoValidado):
            raise ValueError("provisionamento exige admissão validada")
        entry = ProvisioningInput(
            pedido_id=pedido.pedido_id, pedido=validated,
            plano=plan, decisao_aprovacao=decision,
        )
        workflow = (
            self.sensitive_provisioning_workflow
            if sensitive_phase else self.provisioning_workflow
        )
        result = await ctx.run_node(workflow, node_input=entry)
        if isinstance(result, ProvisioningWorkflowResult):
            return result
        return ProvisioningWorkflowResult.model_validate(result)

    @staticmethod
    def _store_provisioning(pedido: Pedido, result: ProvisioningWorkflowResult) -> None:
        by_operation = {item.operacao_id: item for item in pedido.acessos_criados}
        for item in result.recursos_confirmados:
            if item.resultado is not None:
                by_operation[item.resultado.operacao_id] = item.resultado
        pedido.acessos_criados = tuple(by_operation.values())

    @staticmethod
    def _complete_admission(pedido: Pedido, completed: bool) -> None:
        DefaultWorkflowServices._transition(
            pedido, EstadoPedido.CONCLUIDO if completed else EstadoPedido.FALHOU,
        )

    @staticmethod
    def _execution_result(pedido: Pedido, result: object) -> MainExecutionResult:
        return MainExecutionResult(
            pedido_id=pedido.pedido_id,
            situacao=pedido.estado.value,
            tipo=pedido.pedido_validado.tipo if pedido.pedido_validado else None,
            resultado=(result.model_dump(mode="json") if hasattr(result, "model_dump") else result),
            efeitos_iniciados=bool(pedido.acessos_criados or pedido.acessos_revogados),
        )

    async def _resumed_input(
        self, pedido_id: str, resume_inputs: dict[str, Any],
    ) -> tuple[object, object]:
        matches: list[tuple[object, object]] = []
        for interrupt_id, response in resume_inputs.items():
            pending = await self.pendencias.obter_por_interrupcao(pedido_id, interrupt_id)
            if pending is not None:
                matches.append((pending, response))
        if not matches:
            raise ValueError("resposta retomada não corresponde a uma pendência deste pedido")
        return max(matches, key=lambda pair: pair[0].criada_em)

    async def _audit_approval(self, pedido_id: str, decision: DecisaoGestor) -> None:
        try:
            await self.audit.emit(AuditEventDraft(
                pedido_id=pedido_id,
                etapa=EtapaAuditoria.APROVACAO,
                tipo="decisao_gestor_registrada",
                detalhe={"decisao": decision.decisao.value,
                         "gestor_id": decision.gestor_id,
                         "pendencia_id": decision.pendencia_id},
                fonte="default_workflow",
                pendencia_id=decision.pendencia_id,
            ))
        except Exception:
            return

    async def _pedido(self, pedido_id: str) -> Pedido:
        pedido = await self.pedidos.obter(pedido_id)
        if pedido is None:
            raise LookupError("pedido não encontrado")
        return pedido

    async def _save(self, pedido: Pedido) -> None:
        pedido.atualizado_em = datetime.now(timezone.utc)
        await self.pedidos.salvar(pedido)

    @staticmethod
    def _transition(pedido: Pedido, destination: EstadoPedido) -> None:
        if pedido.estado == destination:
            return
        transicionar(pedido, destination)
        if destination == EstadoPedido.CONCLUIDO:
            pedido.concluido_em = datetime.now(timezone.utc)

    @staticmethod
    def _can_ask(validation: ResultadoValidacaoPedido) -> bool:
        return bool(validation.problemas) and all(
            problem.tipo.value != "falha_tecnica" for problem in validation.problemas
        )

    @staticmethod
    def _clarification_value(field: str, text: str) -> str | None:
        value = " ".join(text.strip().split()).strip(" \t\r\n\"'“”‘’")
        if field == "tipo":
            normalized = value.casefold()
            if "admiss" in normalized or "contrata" in normalized:
                return "admissao"
            if "deslig" in normalized or "demiss" in normalized:
                return "desligamento"
            return None

        labels = {
            "time": r"(?:time|equipe)",
            "cargo": r"cargo",
            "nivel": r"n[ií]vel",
            "pessoa": r"(?:nome(?:\s+da\s+pessoa)?|pessoa)",
        }
        label = labels.get(field)
        if label:
            occurrences = tuple(re.finditer(rf"\b{label}\b", value, re.IGNORECASE))
            if occurrences:
                value = value[occurrences[-1].end():].strip()
                value = re.sub(
                    r"^(?:dele|dela|deles|delas|da pessoa|do colaborador)\s+",
                    "", value, count=1, flags=re.IGNORECASE,
                )
                value = re.sub(
                    r"^(?:(?:do|da|de|dos|das|o|a|é|eh|será|seria|fica|ficará)\s+)+",
                    "", value, count=1, flags=re.IGNORECASE,
                )
                value = re.split(
                    r"\s+(?:será|seria|é|eh|fica|ficará|conforme|porque|pois|começa|inicia|para)\b",
                    value, maxsplit=1, flags=re.IGNORECASE,
                )[0]
                value = re.split(r"[,;.!?]", value, maxsplit=1)[0]
                if field == "cargo":
                    value = re.sub(
                        r"\s+(?:j[uú]nior|pleno|plena|s[eê]nior)$", "",
                        value, flags=re.IGNORECASE,
                    )
            else:
                value = re.sub(
                    rf"^(?:(?:é|eh)\s+)?(?:(?:do|da|de|o|a)\s+)?{label}"
                    rf"(?:\s+(?:de|do|da|é|eh))?\s*[:,-]?\s*",
                    "", value, count=1, flags=re.IGNORECASE,
                ).strip()
        value = value.strip(" \t\r\n\"'“”‘’.,;:!?-")
        return value or None

    @staticmethod
    def _text_response_schema() -> dict[str, Any]:
        return {
            "type": "OBJECT",
            "properties": {"texto": {"type": "STRING"}},
            "required": ["texto"],
            "additionalProperties": False,
        }


def build_default_workflow_executor(database: Database, audit: AuditService) -> ADKWorkflowExecution:
    services = DefaultWorkflowServices(database, audit)
    sessions = SessaoPedidoSqliteRepository(database)
    workflow_executions = DurableExecutionService(WorkflowExecutionSqliteRepository(database))
    workflow = create_main_workflow(MainWorkflowDependencies(
        interpreter=services.interpreter,
        validator=services.validator,
        run_admission_with_context=services.executar_admissao,
        resume_admission_with_context=services.retomar_admissao,
        run_offboarding_with_context=services.executar_desligamento,
        create_clarification=services.abrir_esclarecimento,
        resume_clarification=services.retomar_esclarecimento,
        record_interpretation=services.registrar_interpretacao,
        record_validation=services.registrar_validacao,
        record_failure=services.registrar_falha,
    ))
    return ADKWorkflowExecution(
        workflow=workflow,
        session_service=services.session_service,
        sessions=sessions,
        executions=workflow_executions,
        pendencias=services.pendencias,
        project_result=services.projetar_resultado,
        audit=audit,
    )


__all__ = ["DefaultWorkflowServices", "build_default_workflow_executor"]
