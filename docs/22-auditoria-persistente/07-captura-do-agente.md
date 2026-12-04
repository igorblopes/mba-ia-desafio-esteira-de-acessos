# Captura do agente

`InterpretationService` registra explicitamente `pedido_estruturado` após o
JSON ser validado como `PedidoInterpretado`, além de registrar falha de
interpretação. O modelo não recebe acesso ao serviço de auditoria para decidir
permissões.
