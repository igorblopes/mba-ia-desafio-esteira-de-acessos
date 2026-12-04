# Consulta da trilha

`GET /pedidos/{id}/trilha` devolve uma lista JSON ordenada pelo repositório por
sequência, horário e identificador. Cada item público contém `horario`, `etapa`
e `detalhe`. Eventos de outros pedidos não são retornados.
