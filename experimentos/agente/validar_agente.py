"""Validação controlada do agente; só chama Gemini se GOOGLE_API_KEY existir."""
from __future__ import annotations

import asyncio
import json
import os

from esteira_acessos.agents import AgentSettings, InterpretationService
from esteira_acessos.agents.config import AgentConfigurationError
from esteira_acessos.agents.schemas import InterpretationContext, InterpretationRequest
from esteira_acessos.agents.service import StructuredOutputError, parse_structured_output
from esteira_acessos.domain.enums import TipoPedido


async def real_cases() -> dict:
    service = InterpretationService()
    cases = [
        ("carla", "Admissão da Carla Mendes, engenheira de software plena no time de Risco."),
        ("rodrigo", "Vamos contratar Rodrigo Salles como analista de produto pleno."),
        ("beatriz", "A Beatriz Nunes começa como engenheira de software sênior na Plataforma."),
        ("tiago", "Admitir Tiago Prado, engenheiro de software sênior no time Plataforma."),
        ("renata", "Integração da Renata Duarte, engenheira de software júnior em Pagamentos."),
        ("marcos", "Desligar Marcos Vieira."),
        ("priscila", "Encerrar o vínculo de Priscila Alencar."),
    ]
    observed = {}
    for key, text in cases:
        result = await service.interpretar(InterpretationRequest(texto=text, pedido_id=key))
        observed[key] = {
            "tipo": result.pedido.tipo.value if result.pedido.tipo else None,
            "pessoa": result.pedido.pessoa,
            "time": result.pedido.time,
            "cargo": result.pedido.cargo,
            "nivel": result.pedido.nivel,
            "latency_ms": round(result.metrics.latency_ms, 2),
            "events": result.metrics.event_count,
        }
    complementary = await service.interpretar(InterpretationRequest(
        pedido_id="rodrigo",
        texto="É do time Jurídico.",
        modalidade="complementar",
        contexto=InterpretationContext(
            pedido_anterior={
                "tipo": TipoPedido.ADMISSAO.value,
                "pessoa": "Rodrigo Salles",
                "cargo": "analista de produto",
                "nivel": "pleno",
            },
            campo_solicitado="time",
            motivo="time ausente",
        ),
    ))
    observed["complementar_juridico"] = complementary.pedido.model_dump(mode="json")
    return observed


async def main() -> None:
    settings = AgentSettings.from_environment()
    controlled = {"status": "VALIDADO", "structural_cases": 5}
    assert parse_structured_output('{"tipo":"admissao","pessoa":"Carla Mendes","time":null,"cargo":null,"nivel":null}').pessoa == "Carla Mendes"
    for invalid in ("", "texto livre", '{"tipo":"admissao","pessoa":"x","acessos":["admin"]}'):
        try:
            parse_structured_output(invalid)
        except StructuredOutputError:
            pass
        else:
            raise AssertionError("saída inválida aceita")
    if not os.getenv("GOOGLE_API_KEY") and not settings.google_genai_use_vertexai:
        try:
            await InterpretationService(settings).interpretar(InterpretationRequest(texto="teste"))
        except AgentConfigurationError:
            controlled["gemini"] = "BLOQUEADO_NO_API_KEY"
        print(json.dumps(controlled, ensure_ascii=False))
        return
    try:
        controlled["cases"] = await real_cases()
    except Exception as exc:
        controlled["gemini"] = "FALHA_EXECUCAO"
        controlled["error_type"] = type(exc).__name__
        controlled["error_message"] = str(exc)[:300]
        print(json.dumps(controlled, ensure_ascii=False))
        return
    controlled["gemini"] = "VALIDADO"
    print(json.dumps(controlled, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
