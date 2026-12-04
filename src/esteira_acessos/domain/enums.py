from enum import StrEnum


class TipoPedido(StrEnum):
    ADMISSAO = "admissao"
    DESLIGAMENTO = "desligamento"


class SituacaoPublica(StrEnum):
    AGUARDANDO_RESPOSTA = "aguardando_resposta"
    CONCLUIDO = "concluido"
    FALHOU = "falhou"


class EstadoPedido(StrEnum):
    RECEBIDO = "recebido"
    INTERPRETANDO = "em_interpretacao"
    VALIDANDO = "em_validacao"
    AGUARDANDO_INFORMACOES = "aguardando_informacoes"
    VALIDADO = "validado"
    PROVISIONANDO = "em_provisionamento"
    AGUARDANDO_APROVACAO = "aguardando_aprovacao"
    REVOGANDO = "em_revogacao"
    CONCLUIDO = "concluido"
    FALHOU = "falhou"


class TipoPendencia(StrEnum):
    DADO_FALTANTE = "dado_faltante"
    APROVACAO = "aprovacao"


class EstadoPendencia(StrEnum):
    AGUARDANDO_RESPOSTA = "aguardando_resposta"
    CONSUMIDA = "consumida"


class SistemaExterno(StrEnum):
    EMAIL = "email"
    GITHUB = "github"
    CHAT = "chat"
    NUVEM = "nuvem"


class TipoOperacao(StrEnum):
    CONCEDER = "conceder"
    REVOGAR = "revogar"


class EstadoOperacao(StrEnum):
    PLANEJADA = "planejada"
    EM_EXECUCAO = "em_execucao"
    AGUARDANDO_RETENTATIVA = "aguardando_retentativa"
    AGUARDANDO_RECONCILIACAO = "aguardando_reconciliacao"
    CONCLUIDA = "concluida"
    FALHOU = "falhou"


class ResultadoSemantico(StrEnum):
    CRIADO = "criado"
    JA_EXISTENTE = "ja_existente"
    REMOVIDO = "removido"
    JA_AUSENTE = "ja_ausente"
    FALHA_TRANSITORIA_SEM_EFEITO = "falha_transitoria_sem_efeito"
    RESULTADO_AMBIGUO = "resultado_ambiguo"
    FALHA_PERMANENTE = "falha_permanente"


class DecisaoAprovacao(StrEnum):
    APROVADO = "aprovado"
    RECUSADO = "recusado"


class EstadoAprovacao(StrEnum):
    PENDENTE = "pendente"
    APROVADA = "aprovada"
    RECUSADA = "recusada"


class EstadoExecucaoWorkflow(StrEnum):
    EXECUTANDO = "executando"
    SUSPENSA = "suspensa"
    RETOMADA = "retomada"
    CONCLUIDA = "concluida"


class EstadoTentativa(StrEnum):
    INICIADA = "iniciada"
    CONCLUIDA = "concluida"
    FALHOU = "falhou"


class EtapaAuditoria(StrEnum):
    RECEBIMENTO = "recebimento"
    INTERPRETACAO = "interpretacao"
    VALIDACAO = "validacao"
    DIRETORIO = "diretorio"
    PENDENCIA = "pendencia"
    POLITICA = "politica"
    APROVACAO = "aprovacao"
    OPERACAO = "operacao"
    RECONCILIACAO = "reconciliacao"
    CONCLUSAO = "conclusao"
    FALHA = "falha"


class ResultadoConsulta(StrEnum):
    ENCONTRADO = "encontrado"
    INEXISTENTE = "inexistente"
    ENTRADA_INVALIDA = "entrada_invalida"
    ERRO_TECNICO = "erro_tecnico"
    INDISPONIVEL = "indisponivel"


class ResultadoValidacao(StrEnum):
    VALIDADO = "validado"
    AGUARDANDO_INFORMACOES = "aguardando_informacoes"
    INVALIDO = "invalido"
    AMBIGUO = "ambiguo"
    FALHA_TECNICA = "falha_tecnica"


class TipoProblemaValidacao(StrEnum):
    CAMPO_AUSENTE = "campo_ausente"
    ENTIDADE_INEXISTENTE = "entidade_inexistente"
    VALOR_INVALIDO = "valor_invalido"
    INFORMACAO_AMBIGUA = "informacao_ambigua"
    INFORMACAO_CONTRADITORIA = "informacao_contraditoria"
    IDENTIFICACAO_INSUFICIENTE = "identificacao_insuficiente"
    FALHA_TECNICA = "falha_tecnica"
