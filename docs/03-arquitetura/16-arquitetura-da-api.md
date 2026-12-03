# 16. Arquitetura da API

FastAPI em `http://localhost:8000`, com handlers finos e serviços de aplicação. Contrato não é ampliado:

- `POST /pedidos` recebe `{texto}` e retorna 201 com objeto do pedido.
- `POST /pedidos/{pedido_id}/respostas` recebe `pendencia_id` e resposta; retorna 200 ou 409.
- `GET /pedidos/{pedido_id}` retorna o objeto oficial ou 404.
- `GET /pedidos/{pedido_id}/trilha` retorna lista ordenada ou 404.

As três situações públicas e os dois tipos de pendência permanecem exatamente os definidos no enunciado. A API carrega estado persistido, dispara execução idempotente e não expõe detalhes internos como novo estado.

