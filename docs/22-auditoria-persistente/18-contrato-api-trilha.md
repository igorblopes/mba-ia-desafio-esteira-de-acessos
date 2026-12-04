# Contrato da API da trilha

`GET /pedidos/{pedido_id}/trilha` consulta `AuditoriaSqliteRepository`, retorna
lista JSON ordenada e usa 404 para pedido inexistente. Cada item público expõe
horário, etapa e detalhe; referências técnicas internas não atravessam o schema.
