# 15. Matriz de idempotência

| Sistema | Operação | Idempotência nativa | Risco | Estratégia potencial suportada |
|---|---|---|---|---|
| e-mail | criar | sim por rejeição 409 | retry cego pode gerar erro, não duplicidade | consultar/aceitar 201 ou 409 como estado existente |
| e-mail | remover | estado idempotente; 204/404 | semântica de erro repetido | tratar 404 como já ausente após auditoria |
| GitHub | PUT membro | sim, conjunto + `ja_era_membro` | efeito ambíguo em 504 | repetir/reconciliar associação |
| GitHub | DELETE membro | estado idempotente, 204 | não distingue ausência no corpo | consultar lista/registro |
| chat | POST membro | somente mesma `(canal,Idempotency-Key)` | chave nova duplica; 504 pode ter gravado | chave estável e consulta |
| chat | DELETE membro | remove todos os registros do e-mail | alcance amplo dentro do canal | filtrar canal + pessoa e auditar |
| nuvem | POST papel | não existe | toda repetição cria novo id | consultar por e-mail/papel antes e depois |
| nuvem | DELETE id | estado por id | id errado deixa sobra; retry 404 | persistir/coletar id e tratar 404 como ausente |

## Estratégias e limites

- Códigos HTTP isolados não bastam: 504 pode esconder efeito.
- Chave estável só é suportada pelo chat; não deve ser inventada como garantia na nuvem.
- Consultas de estado permitem reconciliação de chat/nuvem, mas não têm operação de “claim” atômica.
- Deduplicação preventiva e controle de operação em andamento serão necessários para reduzir corrida na nuvem.
- Backoff e timeout são decisões futuras; modo lento prova que timeout do cliente pode ser menor que a escrita real.
- O registro administrativo é evidência, não mecanismo operacional permitido.

