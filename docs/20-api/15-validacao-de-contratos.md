# Validação de contratos

Validações executadas nesta etapa:

- OpenAPI contém exatamente as quatro rotas oficiais.
- `false` é aceito como booleano estrito.
- `"true"` é rejeitado.
- texto em branco é rejeitado.
- GET de pedido e trilha inexistentes retorna 404.
- abertura sem executor retorna 503, sem resposta fictícia.
- `pytest`: 10 testes aprovados.
