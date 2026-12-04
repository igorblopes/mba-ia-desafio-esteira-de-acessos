# Matriz de recuperação

| Sistema | `503` | `504`/timeout | Consulta |
|---|---|---|---|
| E-mail | retry limitado | listar contas | email |
| GitHub | retry limitado | listar membros | time |
| Chat | retry com mesma chave | listar registros | canal |
| Nuvem | retry limitado | reconciliar, sem novo POST automático | email/papel |
