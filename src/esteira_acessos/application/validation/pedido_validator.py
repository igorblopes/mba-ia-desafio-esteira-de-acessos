from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping

from ...application.contracts import DiretorioGateway
from ...application.audit import AuditEventDraft, AuditService
from ...domain.enums import EtapaAuditoria, ResultadoConsulta, ResultadoValidacao, TipoPedido, TipoProblemaValidacao
from ...domain.models import (
    Cargo, Colaborador, PedidoAdmissaoValidado, PedidoDesligamentoValidado,
    PedidoInterpretado, ProblemaValidacao, ResultadoValidacaoPedido,
)
from ...domain.value_objects import EmailCorporativo


CAMPOS_OBRIGATORIOS: Mapping[TipoPedido, tuple[str, ...]] = {
    TipoPedido.ADMISSAO: ("tipo", "pessoa", "time", "cargo", "nivel"),
    TipoPedido.DESLIGAMENTO: ("tipo", "pessoa"),
}


def normalizar(valor: str) -> str:
    decomposed = unicodedata.normalize("NFKD", valor.strip().casefold())
    sem_acento = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"[\s_-]+", "-", sem_acento)


def normalizar_cargo(valor: str) -> str:
    """Ignora flexão de gênero ao comparar cargo falado com o catálogo MCP."""
    tokens = normalizar(valor).split("-")
    return "-".join(token[:-1] if token.endswith(("a", "o")) else token for token in tokens)


def normalizar_nivel(valor: str) -> str:
    """Aceita flexões comuns (pleno/plena) sem relaxar a validação do catálogo."""
    nivel = normalizar(valor)
    return nivel[:-1] if nivel.endswith(("a", "o")) else nivel


def _texto(valor: str | None) -> str | None:
    if valor is None:
        return None
    compactado = " ".join(valor.split())
    return compactado or None


class PedidoValidator:
    """Barreira determinística entre interpretação e qualquer execução."""

    def __init__(self, diretorio: DiretorioGateway, audit: AuditService | None = None):
        self.diretorio = diretorio
        self.audit = audit

    async def validar(
        self, pedido: PedidoInterpretado, *, pedido_id: str | None = None,
        session_id: str | None = None,
    ) -> ResultadoValidacaoPedido:
        result = await self._validar_impl(pedido)
        if self.audit is not None and pedido_id is not None:
            try:
                await self.audit.emit(AuditEventDraft(
                    pedido_id=pedido_id, etapa=EtapaAuditoria.VALIDACAO,
                    tipo="validacao_concluida", detalhe={
                        "resultado": result.resultado.value,
                        "problemas": [problem.model_dump(mode="json") for problem in result.problemas],
                    }, fonte="pedido_validator", session_id=session_id,
                ))
            except Exception:
                pass
        return result

    async def _validar_impl(self, pedido: PedidoInterpretado) -> ResultadoValidacaoPedido:
        pedido = self._normalizar_pedido(pedido)
        problemas = self._problemas_estruturais(pedido)
        if problemas:
            return self._resultado(pedido, problemas)
        try:
            if pedido.tipo == TipoPedido.ADMISSAO:
                return await self._validar_admissao(pedido)
            if pedido.tipo == TipoPedido.DESLIGAMENTO:
                return await self._validar_desligamento(pedido)
        except Exception:
            return self._resultado(pedido, (self._problema(
                "diretorio", TipoProblemaValidacao.FALHA_TECNICA,
                "Não foi possível concluir a consulta ao diretório.",
            ),))
        return self._resultado(pedido, (self._problema(
            "tipo", TipoProblemaValidacao.INFORMACAO_AMBIGUA,
            "O pedido é de admissão ou desligamento?", necessario="tipo",
        ),))

    async def _validar_admissao(self, pedido: PedidoInterpretado) -> ResultadoValidacaoPedido:
        problemas: list[ProblemaValidacao] = []
        confirmados: dict[str, str] = {}
        nome = pedido.pessoa
        if nome:
            try:
                email = EmailCorporativo.a_partir_do_nome(nome).valor
            except ValueError:
                problemas.append(self._problema(
                    "pessoa", TipoProblemaValidacao.IDENTIFICACAO_INSUFICIENTE,
                    "Informe o nome completo da pessoa.", nome, "nome completo",
                ))
            else:
                confirmados.update({"pessoa": nome, "email": email})

        time = None
        if pedido.time:
            status, time = await self.diretorio.consultar_time(pedido.time)
            if status == ResultadoConsulta.ERRO_TECNICO or status == ResultadoConsulta.INDISPONIVEL:
                problemas.append(self._problema("time", TipoProblemaValidacao.FALHA_TECNICA,
                    "Não foi possível confirmar o time no diretório.", pedido.time))
            elif status != ResultadoConsulta.ENCONTRADO or time is None:
                problemas.append(self._problema("time", TipoProblemaValidacao.ENTIDADE_INEXISTENTE,
                    f"O time {pedido.time} não foi encontrado no diretório da Nimbus.", pedido.time,
                    "nome de um time existente"))
            else:
                confirmados["time"] = time.id

        catalogo = None
        if pedido.cargo or pedido.nivel:
            catalogo = await self.diretorio.listar_cargos()
        cargo = None
        if pedido.cargo and catalogo:
            requested_cargo = normalizar_cargo(pedido.cargo)
            matches = tuple(
                c for c in catalogo.cargos
                if normalizar_cargo(c.id) == requested_cargo
                or normalizar_cargo(c.nome) == requested_cargo
            )
            if len(matches) > 1:
                problemas.append(self._problema("cargo", TipoProblemaValidacao.INFORMACAO_AMBIGUA,
                    "O cargo informado corresponde a mais de uma opção.", pedido.cargo))
            elif not matches:
                problemas.append(self._problema("cargo", TipoProblemaValidacao.ENTIDADE_INEXISTENTE,
                    f"O cargo {pedido.cargo} não foi encontrado no diretório.", pedido.cargo,
                    "nome de um cargo existente"))
            else:
                cargo = matches[0]
                confirmados["cargo"] = cargo.id

        if pedido.nivel and catalogo:
            matches = tuple(
                level for level in catalogo.niveis
                if normalizar_nivel(level) == normalizar_nivel(pedido.nivel)
            )
            if len(matches) != 1:
                kind = (TipoProblemaValidacao.INFORMACAO_AMBIGUA if len(matches) > 1
                        else TipoProblemaValidacao.ENTIDADE_INEXISTENTE)
                problemas.append(self._problema("nivel", kind,
                    f"O nível {pedido.nivel} não foi encontrado no diretório.", pedido.nivel,
                    "junior, pleno ou senior"))
            else:
                confirmados["nivel"] = matches[0]

        if problemas:
            return self._resultado(pedido, tuple(problemas), confirmados)
        assert time is not None and cargo is not None and pedido.pessoa is not None
        colaborador = Colaborador(id=f"novo:{confirmados['email']}", nome=pedido.pessoa,
                                  email=confirmados["email"], time_id=time.id,
                                  cargo_id=cargo.id, nivel=confirmados["nivel"])
        validado = PedidoAdmissaoValidado(
            colaborador=colaborador, time=time, cargo=cargo, nivel=confirmados["nivel"]
        )
        return ResultadoValidacaoPedido(
            resultado=ResultadoValidacao.VALIDADO, pedido_interpretado=pedido,
            informacoes_confirmadas=confirmados, pedido_validado=validado,
        )

    async def _validar_desligamento(self, pedido: PedidoInterpretado) -> ResultadoValidacaoPedido:
        assert pedido.pessoa is not None
        status, colaborador = await self.diretorio.consultar_colaborador(pedido.pessoa)
        if status in {ResultadoConsulta.ERRO_TECNICO, ResultadoConsulta.INDISPONIVEL}:
            return self._resultado(pedido, (self._problema(
                "pessoa", TipoProblemaValidacao.FALHA_TECNICA,
                "Não foi possível confirmar a pessoa no diretório.", pedido.pessoa,
            ),))
        if status != ResultadoConsulta.ENCONTRADO or colaborador is None:
            return self._resultado(pedido, (self._problema(
                "pessoa", TipoProblemaValidacao.ENTIDADE_INEXISTENTE,
                f"A pessoa {pedido.pessoa} não foi encontrada no diretório.", pedido.pessoa,
                "nome completo ou e-mail de um colaborador",
            ),))
        confirmados = {"pessoa": colaborador.nome, "colaborador_id": colaborador.id}
        if colaborador.email:
            confirmados["email"] = str(colaborador.email)
        validado = PedidoDesligamentoValidado(colaborador=colaborador)
        return ResultadoValidacaoPedido(
            resultado=ResultadoValidacao.VALIDADO, pedido_interpretado=pedido,
            informacoes_confirmadas=confirmados, pedido_validado=validado,
        )

    @staticmethod
    def _normalizar_pedido(pedido: PedidoInterpretado) -> PedidoInterpretado:
        return pedido.model_copy(update={
            field: _texto(getattr(pedido, field))
            for field in ("pessoa", "time", "cargo", "nivel")
        })

    def _problemas_estruturais(self, pedido: PedidoInterpretado) -> tuple[ProblemaValidacao, ...]:
        if pedido.tipo is None:
            return (self._problema("tipo", TipoProblemaValidacao.INFORMACAO_AMBIGUA,
                                   "O pedido é de admissão ou desligamento?", necessario="tipo"),)
        return tuple(self._problema(field, TipoProblemaValidacao.CAMPO_AUSENTE,
                                    f"Informe {self._label(field)}.", necessario=field)
                     for field in CAMPOS_OBRIGATORIOS[pedido.tipo]
                     if field != "tipo" and getattr(pedido, field) is None)

    @staticmethod
    def _label(field: str) -> str:
        return {"pessoa": "o nome da pessoa", "time": "o time", "cargo": "o cargo", "nivel": "o nível"}.get(field, field)

    @staticmethod
    def _problema(campo, tipo, mensagem, valor=None, necessario=None):
        return ProblemaValidacao(campo=campo, tipo=tipo, mensagem=mensagem,
                                 valor_informado=valor, informacao_necessaria=necessario)

    @staticmethod
    def _resultado(pedido, problemas, confirmados=None):
        problemas = tuple(problemas)
        if any(p.tipo == TipoProblemaValidacao.FALHA_TECNICA for p in problemas):
            status = ResultadoValidacao.FALHA_TECNICA
        elif any(p.tipo in {TipoProblemaValidacao.INFORMACAO_AMBIGUA,
                            TipoProblemaValidacao.INFORMACAO_CONTRADITORIA} for p in problemas):
            status = ResultadoValidacao.AMBIGUO
        elif any(p.tipo in {TipoProblemaValidacao.ENTIDADE_INEXISTENTE,
                            TipoProblemaValidacao.VALOR_INVALIDO,
                            TipoProblemaValidacao.IDENTIFICACAO_INSUFICIENTE} for p in problemas):
            status = ResultadoValidacao.INVALIDO
        else:
            status = ResultadoValidacao.AGUARDANDO_INFORMACOES
        return ResultadoValidacaoPedido(resultado=status, pedido_interpretado=pedido,
                                        informacoes_confirmadas=confirmados or {}, problemas=problemas)
