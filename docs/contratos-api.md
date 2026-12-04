# Contratos HTTP

Rotas oficiais: POST /pedidos, POST /pedidos/{pedido_id}/respostas, GET /pedidos/{pedido_id} e GET /pedidos/{pedido_id}/trilha.

Schemas reais: src/esteira_acessos/api/schemas.py. A resposta sempre contém pedido_id, situacao, pendencia, pedido e acessos. Pendências são dado_faltante ou aprovacao; aprovado usa StrictBool. Detalhes e códigos estão em docs/20-api.
