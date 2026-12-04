# Contrato oficial

| Método | Caminho | Sucesso | Erros obrigatórios |
|---|---|---:|---|
| POST | `/pedidos` | 201 | 422 estrutural, 503 sem executor |
| POST | `/pedidos/{pedido_id}/respostas` | 200 | 404, 409, 422 |
| GET | `/pedidos/{pedido_id}` | 200 | 404 |
| GET | `/pedidos/{pedido_id}/trilha` | 200 | 404 |

As três rotas de pedido retornam `pedido_id`, `situacao`, `pendencia`, `pedido` e
`acessos`. Situações públicas são somente `aguardando_resposta`, `concluido` e
`falhou`.
