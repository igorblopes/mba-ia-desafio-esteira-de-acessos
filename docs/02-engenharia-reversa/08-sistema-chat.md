# 8. Sistema de chat

Implementação: `nimbus/sistemas.py:233-278`; estado `canais_chat` é `dict[canal,list[registro]]` e `chaves_chat` é `dict[(canal,chave),registro]`.

`POST /chat/canais/{canal}/membros` recebe `{email}` e opcionalmente o cabeçalho `Idempotency-Key`. Sem chave, cada chamada cria novo registro; se já havia o e-mail, o efeito é `duplicado`, mas a resposta continua 201. Com chave nova, cria e memoriza o registro; com a mesma tupla `(canal,chave)`, retorna 200 e o registro anterior, sem nova criação, efeito `ja_existia`.

A chave é registrada somente depois de `novo_registro_chat` retornar. Em `grava_e_falha`, a criação fica armazenada e a resposta é 504; a chave continua associada, portanto reutilizar a mesma chave é a forma segura de descobrir/reobter a operação. Chaves diferentes para o mesmo canal/recurso criam duplicidade — comprovado com dois registros e efeitos `criado`, `duplicado`.

`GET /chat/canais/{canal}/membros` lista registros, inclusive repetidos. `DELETE /chat/canais/{canal}/membros/{email}` remove todos os registros daquele e-mail no canal e apaga chaves que apontavam para eles; se não houver registros, responde 204 com efeito `nao_encontrado`.

Risco: gerar uma chave aleatória por retry equivale a remover a proteção nativa. A chave precisa ser estável por operação lógica, canal e pessoa.

