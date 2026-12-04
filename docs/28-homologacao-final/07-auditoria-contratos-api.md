# Auditoria de contratos

OpenAPI da API respondeu HTTP 200 no clone limpo e as quatro rotas estão documentadas. O contrato de escrita não pôde ser homologado funcionalmente: POST /pedidos retornou 503 antes de criar pedido.

O 503 é coerente com o tratamento explícito de ExecucaoNaoConfigurada em routes.py, mas reprova a execução oficial.
