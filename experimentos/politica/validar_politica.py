"""Validação isolada do motor de políticas; não chama ADK, MCP ou HTTP."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from esteira_acessos.application.policy import PolicyLoader, PolicyStructureError
from esteira_acessos.domain.models import Cargo, Colaborador, PedidoAdmissaoValidado, Time
from esteira_acessos.domain.policy_engine import PolicyEngine
from esteira_acessos.domain.value_objects import EmailCorporativo


PROFILES = (
    ("Carla Mendes", "risco", "pleno", 8, 0),
    ("Rodrigo Salles", "dados", "pleno", 8, 0),
    ("Beatriz Nunes", "plataforma", "senior", 8, 2),
    ("Tiago Prado", "plataforma", "senior", 8, 2),
    ("Renata Duarte", "pagamentos", "junior", 7, 0),
)


def validated(name: str, team: str, level: str, cargo: str = "engenharia") -> PedidoAdmissaoValidado:
    return PedidoAdmissaoValidado(
        colaborador=Colaborador(id=name.lower().replace(" ", "-"), nome=name),
        time=Time(id=team, nome=team.title()),
        cargo=Cargo(id=cargo, nome=cargo),
        nivel=level,
    )


def main() -> None:
    loaded = PolicyLoader().carregar()
    engine = PolicyEngine(loaded.policy)
    matrix = []
    for name, team, level, expected_non_sensitive, expected_sensitive in PROFILES:
        plan = engine.calcular(validated(name, team, level), f"pedido-{team}-{level}", loaded.content_hash)
        assert len(plan.nao_sensiveis) == expected_non_sensitive
        assert len(plan.sensiveis) == expected_sensitive
        assert len(plan.todos) == len({resource.identidade.chave for resource in plan.todos})
        assert plan.politica_hash == loaded.content_hash
        matrix.append({
            "pessoa": name,
            "time": team,
            "nivel": level,
            "nao_sensiveis": [f"{r.sistema.value}:{r.recurso}" for r in plan.nao_sensiveis],
            "sensiveis": [f"{r.sistema.value}:{r.recurso}" for r in plan.sensiveis],
        })

    first = engine.calcular(validated("Carla Mendes", "risco", "pleno"), "p1")
    second = engine.calcular(validated("Carla Mendes", "risco", "pleno", cargo="produto"), "p2")
    assert [(r.sistema, r.recurso) for r in first.todos] == [(r.sistema, r.recurso) for r in second.todos]
    assert EmailCorporativo.a_partir_do_nome("João Antônio da Silva").valor == "joao.silva@nimbus.dev"
    assert EmailCorporativo.a_partir_do_nome("Ana Maria de Souza").valor == "ana.souza@nimbus.dev"

    with tempfile.TemporaryDirectory() as directory:
        invalid = Path(directory) / "politica-invalida.json"
        invalid.write_text(json.dumps({"todos": {}}), encoding="utf-8")
        try:
            PolicyLoader(invalid).carregar()
        except PolicyStructureError:
            pass
        else:
            raise AssertionError("política estruturalmente inválida foi aceita")

    assert len(engine.catalogo_recursos()) == 19
    print(json.dumps({"status": "VALIDADO", "profiles": matrix, "catalogo": 19}, ensure_ascii=False))


if __name__ == "__main__":
    main()
