# 11. Endpoints administrativos

| Endpoint | Entrada/saída | Efeito e uso |
|---|---|---|
| `POST /admin/reset` | sem corpo; 200 `{"situacao":...}` | chama `Estado.reset`, recria acessos iniciais, limpa registro e falhas |
| `POST /admin/falhas` | mapa sistema → `{modo,vezes,ms?}`; 200 mapa atual; 422 sistema/modo inválido | configura contador; `lento` exige `ms`; modo `nenhum` remove configuração |
| `GET /admin/falhas` | sem entrada; 200 configuração dos quatro sistemas | inspeção |
| `GET /admin/registro` | sem entrada; lista 200 | chamadas ordenadas por `seq`, com início/fim, sistema, operação, alvo, corpo, status, efeito |
| `GET /admin/estado?email=...` | e-mail obrigatório; 200 consolidado | contagem por canal/papel e associações atuais |

Os efeitos possíveis são `criado`, `ja_existia`, `duplicado`, `removido`, `nao_encontrado` e `nenhum`. O registro permite provar criação, duplicidade, remoção, retries, falhas e paralelismo. Para duas chamadas, há sobreposição quando `inicio_A < fim_B` e `inicio_B < fim_A`; na prática os quatro experimentos corretos começaram em 22:27:40.024–.028 e terminaram em 22:27:40.825–.826.

Esses endpoints são ferramentas de teste/observação, não dependências operacionais da solução definitiva.

