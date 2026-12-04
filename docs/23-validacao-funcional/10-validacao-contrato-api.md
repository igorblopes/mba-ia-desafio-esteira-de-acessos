# Contrato da API

| Operação | Observado |
|---|---:|
| POST /pedidos | 201 |
| GET pedido existente | 200 |
| GET trilha existente | 200, lista JSON |
| GET pedido inexistente | 404 |
| Booleano textual | 422 |

A resposta de pedido possui pedido_id, situacao, pendencia, pedido e acessos. O app padrão retorna 503 para comandos sem executor configurado.
