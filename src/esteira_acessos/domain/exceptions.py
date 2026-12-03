class ErroDominio(Exception):
    """Base para violações ou resultados relevantes ao domínio."""


class PedidoInvalido(ErroDominio):
    pass


class TransicaoInvalida(ErroDominio):
    pass


class PendenciaInexistente(ErroDominio):
    pass


class PendenciaIncompativel(ErroDominio):
    pass


class PendenciaJaConsumida(ErroDominio):
    pass


class RecursoInvalido(ErroDominio):
    pass


class PlanoInconsistente(ErroDominio):
    pass


class OperacaoInvalida(ErroDominio):
    pass


class InvarianteViolada(ErroDominio):
    pass
