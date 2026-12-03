from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

from ..domain.enums import SistemaExterno
from ..domain.models import PoliticaAcessos, RecursoPolitica


class PolicyError(ValueError):
    """Base para falhas de carregamento ou estrutura da política."""


class PolicyReadError(PolicyError):
    pass


class PolicyStructureError(PolicyError):
    pass


@dataclass(frozen=True)
class LoadedPolicy:
    policy: PoliticaAcessos
    content_hash: str
    path: Path


class PolicyLoader:
    """Lê e valida a política oficial sem conhecer infraestrutura externa."""

    REQUIRED_BLOCKS = frozenset({"todos", "por_time", "por_nivel", "sensiveis"})

    def __init__(self, path: Path | None = None):
        self.path = (path or Path(__file__).resolve().parents[3] / "dados" / "politica.json").resolve()

    def carregar(self) -> LoadedPolicy:
        try:
            raw_bytes = self.path.read_bytes()
        except OSError as exc:
            raise PolicyReadError(f"não foi possível ler a política: {self.path}") from exc
        try:
            raw = json.loads(raw_bytes)
        except json.JSONDecodeError as exc:
            raise PolicyStructureError(f"JSON inválido na política: linha {exc.lineno}") from exc
        policy = self._parse(raw)
        return LoadedPolicy(policy=policy, content_hash=sha256(raw_bytes).hexdigest(), path=self.path)

    def _parse(self, raw: Any) -> PoliticaAcessos:
        if not isinstance(raw, dict) or set(raw) != self.REQUIRED_BLOCKS:
            raise PolicyStructureError("a política deve conter exatamente todos, por_time, por_nivel e sensiveis")
        todos = self._parse_group(raw["todos"], "todos")
        por_time = self._parse_mapping(raw["por_time"], "por_time")
        por_nivel = self._parse_mapping(raw["por_nivel"], "por_nivel")
        sensiveis = self._parse_sensitive(raw["sensiveis"])
        return PoliticaAcessos(todos=todos, por_time=por_time, por_nivel=por_nivel, sensiveis=sensiveis)

    def _parse_group(self, value: Any, context: str, include_github: bool = False) -> tuple[RecursoPolitica, ...]:
        allowed = {"email", "canais", "papeis_nuvem"} | ({"times_github"} if include_github else set())
        if not isinstance(value, dict) or set(value) - allowed:
            raise PolicyStructureError(f"bloco {context} possui campos inválidos")
        resources: list[RecursoPolitica] = []
        if value.get("email") is not None:
            if not isinstance(value["email"], bool):
                raise PolicyStructureError(f"{context}.email deve ser booleano")
            if value["email"]:
                resources.append(RecursoPolitica(sistema=SistemaExterno.EMAIL, recurso="conta"))
        resources.extend(self._list(value.get("canais", []), SistemaExterno.CHAT, context + ".canais"))
        resources.extend(self._list(value.get("papeis_nuvem", []), SistemaExterno.NUVEM, context + ".papeis_nuvem"))
        if include_github:
            resources.extend(self._list(value.get("times_github", []), SistemaExterno.GITHUB, context + ".times_github"))
        return tuple(resources)

    def _parse_mapping(self, value: Any, context: str) -> dict[str, tuple[RecursoPolitica, ...]]:
        if not isinstance(value, dict):
            raise PolicyStructureError(f"bloco {context} deve ser objeto")
        result: dict[str, tuple[RecursoPolitica, ...]] = {}
        for key, group in value.items():
            if not isinstance(key, str) or not key.strip():
                raise PolicyStructureError(f"{context} possui identificador vazio")
            result[key] = self._parse_group(group, f"{context}.{key}", include_github=(context == "por_time"))
        return result

    def _parse_sensitive(self, value: Any) -> tuple[RecursoPolitica, ...]:
        if not isinstance(value, dict) or set(value) - {"times_github", "papeis_nuvem"}:
            raise PolicyStructureError("bloco sensiveis possui campos inválidos")
        return self._list(value.get("times_github", []), SistemaExterno.GITHUB, "sensiveis.times_github") + self._list(
            value.get("papeis_nuvem", []), SistemaExterno.NUVEM, "sensiveis.papeis_nuvem"
        )

    @staticmethod
    def _list(value: Any, system: SistemaExterno, context: str) -> tuple[RecursoPolitica, ...]:
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise PolicyStructureError(f"{context} deve ser uma lista de strings não vazias")
        return tuple(RecursoPolitica(sistema=system, recurso=item) for item in value)
