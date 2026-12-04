# Invariantes e rastreabilidade

| Invariante | Mecanismo | Status |
|---|---|---|
| Evento pertence ao pedido | `pedido_id` obrigatório | implementado |
| Ordem determinística | sequência transacional | validado |
| Histórico não sobrescrito | inserts append-only | implementado |
| Credenciais ausentes | sanitização | validado isoladamente |
| Auditoria não autoriza | serviço sem efeitos | implementado |
| Cobertura funcional completa | integração dos serviços | pendente |
