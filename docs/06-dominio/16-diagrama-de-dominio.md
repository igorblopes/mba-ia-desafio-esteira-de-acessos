# Diagrama de domínio

    classDiagram
      class Pedido
      class PedidoInterpretado
      class PedidoAdmissaoValidado
      class PedidoDesligamentoValidado
      class PlanoAcessos
      class RecursoAcesso
      class OperacaoAcesso
      class TentativaOperacao
      class Pendencia
      class DecisaoGestor
      class EventoAuditoria
      class IdentidadeAcesso
      Pedido "1" *-- "0..1" PedidoInterpretado
      Pedido "1" *-- "0..1" PlanoAcessos
      PlanoAcessos "1" *-- "0..*" RecursoAcesso
      RecursoAcesso "1" *-- "1" IdentidadeAcesso
      Pedido "1" *-- "0..*" OperacaoAcesso
      OperacaoAcesso "1" *-- "0..*" TentativaOperacao
      Pedido "1" *-- "0..1" Pendencia
      Pendencia "1" --> "0..1" DecisaoGestor
      Pedido "1" *-- "0..*" EventoAuditoria

O ADK possui estado de execução próprio; EstadoWorkflow é o contrato serializável de negócio compartilhado, não uma segunda máquina de orquestração.
