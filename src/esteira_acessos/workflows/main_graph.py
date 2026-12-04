from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from google.adk.events import Event, EventActions, RequestInput
from google.adk.agents.context import Context
from google.adk.workflow import DEFAULT_ROUTE, FunctionNode, START, Workflow
from pydantic import BaseModel, ConfigDict, Field

from ..agents.schemas import InterpretationRequest
from ..domain.enums import ResultadoValidacao, TipoPedido
from ..domain.models import PedidoInterpretado, ResultadoValidacaoPedido
from ..application.clarification import construir_pergunta
from ..application.validation import PedidoValidator


class MainWorkflowInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: str = Field(min_length=1)
    texto: str = Field(min_length=1)
    user_id: str = "rh"
    session_id: str | None = None


class MainInterpretationContext(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entrada: MainWorkflowInput
    pedido: PedidoInterpretado


class MainValidationContext(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entrada: MainWorkflowInput
    pedido: PedidoInterpretado
    validacao: ResultadoValidacaoPedido


class MainExecutionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: str
    situacao: str
    tipo: TipoPedido | None = None
    resultado: Any = None
    problemas: tuple[str, ...] = ()
    efeitos_iniciados: bool = False


@dataclass(frozen=True)
class MainWorkflowDependencies:
    interpreter: Any
    validator: PedidoValidator
    run_admission: Callable[[MainValidationContext], Awaitable[Any]] | None = None
    run_offboarding: Callable[[MainValidationContext], Awaitable[Any]] | None = None
    create_clarification: Callable[[MainValidationContext, str], Awaitable[None]] | None = None
    resume_admission: Callable[[MainValidationContext, dict[str, Any]], Awaitable[Any]] | None = None
    resume_clarification: Callable[[MainValidationContext, dict[str, Any]], Awaitable[Any]] | None = None
    record_interpretation: Callable[[MainWorkflowInput, PedidoInterpretado], Awaitable[None]] | None = None
    record_validation: Callable[[MainValidationContext], Awaitable[None]] | None = None
    record_failure: Callable[[MainValidationContext], Awaitable[None]] | None = None
    run_admission_with_context: Callable[[MainValidationContext, Context], Awaitable[Any]] | None = None
    resume_admission_with_context: Callable[[MainValidationContext, dict[str, Any], Context], Awaitable[Any]] | None = None
    run_offboarding_with_context: Callable[[MainValidationContext, Context], Awaitable[Any]] | None = None


def create_main_workflow(dependencies: MainWorkflowDependencies) -> Workflow:
    """Ponto único de entrada ADK; subworkflows são dependências, não cópias."""

    async def receber_pedido(node_input: Any) -> MainWorkflowInput:
        if isinstance(node_input, MainWorkflowInput):
            return node_input
        if isinstance(node_input, dict):
            return MainWorkflowInput.model_validate(node_input)
        content_parts = getattr(node_input, "parts", ())
        text_parts = [getattr(part, "text", None) for part in content_parts]
        text = next((value for value in text_parts if value), None)
        if text is None:
            raise ValueError("entrada inicial do workflow não contém texto estruturado")
        try:
            return MainWorkflowInput.model_validate_json(text)
        except ValueError as exc:
            raise ValueError("entrada inicial do workflow não é MainWorkflowInput") from exc

    async def interpretar_pedido(node_input: MainWorkflowInput) -> MainInterpretationContext:
        interpreted = await dependencies.interpreter.interpretar(InterpretationRequest(
            pedido_id=node_input.pedido_id,
            texto=node_input.texto,
            user_id=node_input.user_id,
            session_id=node_input.session_id,
        ))
        if dependencies.record_interpretation is not None:
            await dependencies.record_interpretation(node_input, interpreted.pedido)
        return MainInterpretationContext(entrada=node_input, pedido=interpreted.pedido)

    async def validar_pedido(node_input: MainInterpretationContext) -> MainValidationContext:
        try:
            result = await dependencies.validator.validar(
                node_input.pedido, pedido_id=node_input.entrada.pedido_id,
                session_id=node_input.entrada.session_id,
            )
        except TypeError:
            # Mantém compatibilidade com validadores injetados legados do domínio.
            result = await dependencies.validator.validar(node_input.pedido)
        context = MainValidationContext(
            entrada=node_input.entrada, pedido=node_input.pedido, validacao=result,
        )
        if dependencies.record_validation is not None:
            await dependencies.record_validation(context)
        return context

    async def rotear_pedido(node_input: MainValidationContext) -> Event:
        validation = node_input.validacao
        if validation.resultado == ResultadoValidacao.VALIDADO:
            assert validation.pedido_validado is not None
            route = validation.pedido_validado.tipo.value
        elif validation.resultado in {
            ResultadoValidacao.AGUARDANDO_INFORMACOES,
            ResultadoValidacao.AMBIGUO,
            ResultadoValidacao.INVALIDO,
        }:
            route = "esclarecimento"
        else:
            route = "falha"
        return Event(
            actions=EventActions(route=route),
            output=node_input.model_dump(mode="json"),
        )

    async def executar_admissao(node_input: dict, ctx: Context) -> Any:
        context = MainValidationContext.model_validate(node_input)
        if context.validacao.pedido_validado is None or context.validacao.pedido_validado.tipo != TipoPedido.ADMISSAO:
            return _invalid_route(context)
        if dependencies.run_admission is None and dependencies.run_admission_with_context is None:
            return MainExecutionResult(pedido_id=context.entrada.pedido_id, situacao="falhou", tipo=TipoPedido.ADMISSAO, resultado="subworkflow de admissão não configurado")
        if ctx.resume_inputs and dependencies.resume_admission_with_context is not None:
            outcome = await dependencies.resume_admission_with_context(context, ctx.resume_inputs, ctx)
        elif ctx.resume_inputs and dependencies.resume_admission is not None:
            outcome = await dependencies.resume_admission(context, ctx.resume_inputs)
        elif dependencies.run_admission_with_context is not None:
            outcome = await dependencies.run_admission_with_context(context, ctx)
        else:
            outcome = await dependencies.run_admission(context)
        if isinstance(outcome, RequestInput):
            return outcome
        if isinstance(outcome, MainExecutionResult):
            return outcome
        return MainExecutionResult(pedido_id=context.entrada.pedido_id, situacao="executado", tipo=TipoPedido.ADMISSAO, resultado=outcome, efeitos_iniciados=True)

    async def executar_desligamento(node_input: dict, ctx: Context) -> MainExecutionResult:
        context = MainValidationContext.model_validate(node_input)
        if context.validacao.pedido_validado is None or context.validacao.pedido_validado.tipo != TipoPedido.DESLIGAMENTO:
            return _invalid_route(context)
        if dependencies.run_offboarding is None and dependencies.run_offboarding_with_context is None:
            return MainExecutionResult(pedido_id=context.entrada.pedido_id, situacao="falhou", tipo=TipoPedido.DESLIGAMENTO, resultado="subworkflow de desligamento não configurado")
        if dependencies.run_offboarding_with_context is not None:
            outcome = await dependencies.run_offboarding_with_context(context, ctx)
        else:
            outcome = await dependencies.run_offboarding(context)
        return MainExecutionResult(pedido_id=context.entrada.pedido_id, situacao="executado", tipo=TipoPedido.DESLIGAMENTO, resultado=outcome, efeitos_iniciados=True)

    async def solicitar_esclarecimento(node_input: dict, ctx: Context) -> Any:
        context = MainValidationContext.model_validate(node_input)
        if ctx.resume_inputs and dependencies.resume_clarification is not None:
            return await dependencies.resume_clarification(context, ctx.resume_inputs)
        message = construir_pergunta(context.validacao.problemas, context.pedido.pessoa)
        if dependencies.create_clarification is not None:
            await dependencies.create_clarification(context, message)
        return RequestInput(
            message=message,
            responseSchema={
                "type": "OBJECT",
                "properties": {"texto": {"type": "STRING"}},
                "required": ["texto"],
                "additionalProperties": False,
            },
        )

    async def registrar_falha(node_input: dict) -> MainExecutionResult:
        context = MainValidationContext.model_validate(node_input)
        if dependencies.record_failure is not None:
            await dependencies.record_failure(context)
        return MainExecutionResult(
            pedido_id=context.entrada.pedido_id,
            situacao="falhou",
            tipo=context.pedido.tipo,
            problemas=tuple(problem.mensagem for problem in context.validacao.problemas),
        )

    async def consolidar(node_input: Any) -> Any:
        if isinstance(node_input, MainExecutionResult):
            return node_input.model_dump(mode="json")
        if isinstance(node_input, dict) and "pedido_id" in node_input and "situacao" in node_input:
            return node_input
        return {"situacao": "aguardando_resposta", "resultado": node_input}

    receive = FunctionNode(func=receber_pedido, name="receber_pedido")
    interpret = FunctionNode(func=interpretar_pedido, name="interpretar_pedido")
    validate = FunctionNode(func=validar_pedido, name="validar_pedido")
    route = FunctionNode(func=rotear_pedido, name="rotear_pedido")
    admission = FunctionNode(
        func=executar_admissao, name="executar_admissao",
        rerun_on_resume=(dependencies.resume_admission is not None
                         or dependencies.resume_admission_with_context is not None),
    )
    offboarding = FunctionNode(
        func=executar_desligamento,
        name="executar_desligamento",
        rerun_on_resume=dependencies.run_offboarding_with_context is not None,
    )
    clarification = FunctionNode(
        func=solicitar_esclarecimento, name="solicitar_esclarecimento",
        rerun_on_resume=dependencies.resume_clarification is not None,
    )
    failure = FunctionNode(func=registrar_falha, name="registrar_falha")
    consolidate = FunctionNode(func=consolidar, name="consolidar_resultado")
    return Workflow(
        name="grafo_principal_nimbus",
        edges=[
            (START, receive), (receive, interpret), (interpret, validate), (validate, route),
            (route, {
                TipoPedido.ADMISSAO.value: admission,
                TipoPedido.DESLIGAMENTO.value: offboarding,
                "esclarecimento": clarification,
                DEFAULT_ROUTE: failure,
            }),
            (admission, consolidate), (offboarding, consolidate),
            (clarification, route), (failure, consolidate),
        ],
    )


def _invalid_route(context: MainValidationContext) -> MainExecutionResult:
    return MainExecutionResult(
        pedido_id=context.entrada.pedido_id, situacao="falhou", tipo=context.pedido.tipo,
        problemas=("roteamento incompatível com o pedido validado",),
    )


__all__ = [
    "MainExecutionResult", "MainInterpretationContext", "MainValidationContext",
    "MainWorkflowDependencies", "MainWorkflowInput", "create_main_workflow",
]
