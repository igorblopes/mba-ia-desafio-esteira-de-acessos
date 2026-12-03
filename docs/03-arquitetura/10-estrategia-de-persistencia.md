# 10. Persistência

## Proposta

SQLite em arquivo configurável, usando biblioteca padrão ou camada leve já disponível, é suficiente para o escopo de um pedido por vez, fornece transações e sobrevive ao restart da API sem infraestrutura adicional. O arquivo deve ficar fora de `dados/`, com diretório criado no startup e WAL/timeout configurados se validados.

Tabelas conceituais: `pedidos`, `estruturas`, `pendencias`, `respostas`, `planos`, `operacoes`, `sessoes`, `eventos_auditoria`. Índices por `pedido_id`, `pendencia_id`, `operation_id` e chave lógica.

## Consistência

Persistir intenção antes do efeito; atualizar operação somente após resposta/reconciliação; transação atômica para consumo de pendência; não marcar concluído se operação aplicável está pendente. O SQLite guarda estado da API, não substitui estado externo.

A forma exata de integrar SQLite à SessionService ADK é hipótese do Passo 5; se o Runner exigir outro armazenamento, manter SQLite como fonte de negócio e um adaptador fino de sessão.

