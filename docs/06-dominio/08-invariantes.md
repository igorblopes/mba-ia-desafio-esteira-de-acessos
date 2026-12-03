# Invariantes

| ID | Regra | Mecanismo | Limite |
|---|---|---|---|
| INV-01 | somente pedido validado executa | Pedido.validar_para_execucao | workflow futuro |
| INV-02 | interpretação não autoriza | PedidoInterpretado com campos extras proibidos | revisão de prompt |
| INV-03 | identidade estável | IdentidadeAcesso e OperacaoAcesso | efeito externo |
| INV-04 | plano sem duplicidade | validador de PlanoAcessos | política futura |
| INV-05 | aprovação vinculada | PendenciaAprovacao e DecisaoGestor | serviço futuro |
| INV-06 | pendência não se repete | consumir | transação futura |
| INV-07 | recusa é decisão | DecisaoAprovacao.RECUSADO | workflow futuro |
| INV-08 | ambiguidade exige reconciliação | ResultadoOperacao | sistema externo |
| INV-09 | conclusão consistente | Pedido.concluir | estado transacional |
| INV-10 | recurso pertence ao colaborador | validação do plano | diretório |
| INV-11 | estados terminais | máquina de estados | persistência |
| INV-12 | auditoria tem pedido | EventoAuditoria.pedido_id | repositório futuro |
