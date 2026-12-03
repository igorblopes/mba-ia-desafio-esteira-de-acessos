# 13. Resiliência e idempotência

## Política geral

Retry somente para falha transitória, com limite/backoff configurável e estado persistido. `indisponivel`/503 pode repetir; 504/timeout é ambíguo e exige consulta antes; 4xx de validação não repete. O pedido só conclui após reconciliação.

| Sistema | Mecanismo |
|---|---|
| E-mail | 201 cria; 409 confirma existente; GET antes/depois; DELETE 404 pode significar já removido |
| GitHub | PUT idempotente; `ja_era_membro`; consulta para resultado ambíguo |
| Chat | chave estável por operação; mesma chave em retry; GET para confirmar |
| Nuvem | GET por e-mail/papel; reaproveitar id encontrado; nunca POST cego após 504 |

Uma operação lógica é criada antes da chamada e reusada em toda retomada. “Criar e compensar duplicidade” é proibido. Em corrida, lock por chave lógica no processo/persistência impede dois criadores; a solução permanece limitada à concorrência de pedidos fora do escopo.

