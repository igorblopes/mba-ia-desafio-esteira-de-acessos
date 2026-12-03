# 7. Sistema GitHub

Implementação: `nimbus/sistemas.py:200-232`; estado `Estado.times_github`, mapa de time para conjunto de e-mails.

| Rota | Resposta/semântica |
|---|---|
| `PUT /github/times/{time}/membros/{email}` | 200 `{time,email,ja_era_membro}`; primeiro efeito `criado`, repetição `ja_existia` |
| `DELETE /github/times/{time}/membros/{email}` | 204; remoção repetida mantém 204 e registra `nao_encontrado` |
| `GET /github/times/{time}/membros` | 200 com `{time,membros}` |

O conjunto torna a associação naturalmente idempotente. O campo `ja_era_membro` e o efeito do registro distinguem primeira associação de repetição. A remoção usa `discard`, logo é segura quanto ao estado, mas a chamada repetida ainda aparece no registro.

Não há corpo para PUT/DELETE; o e-mail é parâmetro de rota e não recebe validação Pydantic. O atraso/falha é aplicado por `escrever`, portanto PUT/DELETE também podem ter 503/504 e efeito ambíguo em `grava_e_falha`.

