from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status

from ..application.http_workflow import (
    ExecucaoNaoConfigurada, HttpWorkflowService, PendenciaConflito, PedidoNaoEncontrado,
)
from ..application.execution import ADKExecutionError
from .schemas import AbrirPedidoRequest, AuditoriaPublica, PedidoEstadoResponse, RespostaPedidoRequest

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


def service(request: Request) -> HttpWorkflowService:
    return request.app.state.workflow_service


@router.post("", response_model=PedidoEstadoResponse, status_code=status.HTTP_201_CREATED)
async def abrir_pedido(body: AbrirPedidoRequest, workflow: HttpWorkflowService = Depends(service)):
    try:
        return await workflow.abrir_pedido(body.texto)
    except ExecucaoNaoConfigurada as exc:
        raise HTTPException(status_code=503, detail="execução do workflow indisponível") from exc
    except ADKExecutionError as exc:
        raise HTTPException(status_code=503, detail="execução do workflow indisponível") from exc


@router.post("/{pedido_id}/respostas", response_model=PedidoEstadoResponse)
async def responder_pendencia(
    pedido_id: str, body: RespostaPedidoRequest, workflow: HttpWorkflowService = Depends(service),
):
    try:
        return await workflow.responder_pendencia(pedido_id, body.pendencia_id, body.resposta)
    except PedidoNaoEncontrado as exc:
        raise HTTPException(status_code=404, detail="pedido não encontrado") from exc
    except PendenciaConflito as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ExecucaoNaoConfigurada as exc:
        raise HTTPException(status_code=503, detail="execução do workflow indisponível") from exc
    except ADKExecutionError as exc:
        raise HTTPException(status_code=503, detail="execução do workflow indisponível") from exc


@router.get("/{pedido_id}", response_model=PedidoEstadoResponse)
async def consultar_pedido(pedido_id: str, workflow: HttpWorkflowService = Depends(service)):
    try:
        return await workflow.consultar_pedido(pedido_id)
    except PedidoNaoEncontrado as exc:
        raise HTTPException(status_code=404, detail="pedido não encontrado") from exc


@router.get("/{pedido_id}/trilha", response_model=list[AuditoriaPublica])
async def consultar_trilha(pedido_id: str, workflow: HttpWorkflowService = Depends(service)):
    try:
        return await workflow.consultar_trilha(pedido_id)
    except PedidoNaoEncontrado as exc:
        raise HTTPException(status_code=404, detail="pedido não encontrado") from exc
