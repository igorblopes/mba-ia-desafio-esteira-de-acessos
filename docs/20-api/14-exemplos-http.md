# Exemplos HTTP

```http
POST /pedidos
Content-Type: application/json

{"texto":"Admissão de Carla Mendes no time de Risco."}
```

```http
POST /pedidos/pedido_x/respostas
Content-Type: application/json

{"pendencia_id":"pendencia_x","resposta":{"aprovado":false}}
```

Consultas: `GET /pedidos/{id}` e `GET /pedidos/{id}/trilha`.
