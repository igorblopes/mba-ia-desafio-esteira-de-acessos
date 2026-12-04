# Abertura de pedidos

`POST /pedidos` cria a identidade estável com `novo_id("pedido")`, persiste o
pedido e delega a execução ao `WorkflowExecutionPort`. A rota não interpreta o
texto, consulta o diretório, calcula política ou executa sistemas externos.

Sem executor composto, a aplicação responde 503 para não fabricar resultado.
