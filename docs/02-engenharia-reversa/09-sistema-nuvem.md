# 9. Sistema de nuvem

Implementação: `nimbus/sistemas.py:279-310`; estado `Estado.papeis_nuvem` é lista de atribuições com id sequencial `atr-N`, e-mail e papel.

| Rota | Contrato |
|---|---|
| `POST /nuvem/papeis` | `{email,papel}` → 201 e nova atribuição; sempre cria, mesmo se par já existir |
| `GET /nuvem/papeis?email=...` | 200 com todas as atribuições filtradas por e-mail |
| `DELETE /nuvem/papeis/{id}` | 204/removido; 404/`nao_encontrado` por id |

Não existe chave de idempotência. O POST marca `duplicado` quando já existe par e ainda cria outro id. O experimento criou `atr-8` e `atr-9` para o mesmo e-mail/papel; ambos apareceram na consulta e foram removidos individualmente.

No cenário `grava_e_falha`, a resposta foi 504 com efeito registrado como `criado`, e a consulta mostrou a atribuição. Logo não se pode repetir cegamente: primeiro consultar por e-mail, comparar o papel e reconciliar o id já existente. Para revogar, coletar ids somente das atribuições da pessoa; nunca apagar por índice ou por papel sem filtrar e-mail.

Há risco adicional de duas operações concorrentes consultarem ausência ao mesmo tempo e ambas criarem. O simulador não oferece lock ou chave nativa; controle de operações em andamento deverá ser responsabilidade da solução.

