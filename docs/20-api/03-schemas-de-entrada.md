# Schemas de entrada

`POST /pedidos` aceita apenas `{ "texto": "..." }`, com texto não vazio após
remoção de espaços. `POST /pedidos/{id}/respostas` aceita `pendencia_id` e uma
única resposta: `{ "texto": "..." }` ou `{ "aprovado": true|false }`.

O campo `aprovado` usa `StrictBool`; strings, números e `null` não são aceitos.
Campos extras são rejeitados.
