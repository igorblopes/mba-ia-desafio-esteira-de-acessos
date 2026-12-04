# Consulta de pedidos

`GET /pedidos/{id}` lê apenas o repositório SQLite e usa o mesmo mapper das
rotas de comando. Não retoma workflow, consome pendência ou chama sistemas
externos. Pedido ausente retorna 404.
