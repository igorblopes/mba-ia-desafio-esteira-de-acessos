# 6. Sistema de e-mail

Implementação: `nimbus/sistemas.py:170-199`; estado em `Estado.contas_email`, um `set[str]`.

| Rota | Entrada | Resposta/efeito |
|---|---|---|
| `POST /email/contas` | JSON `{email}` validado por regex | 201/criado; 409/`ja_existia` se presente |
| `DELETE /email/contas/{email}` | parâmetro de caminho | 204/removido; 404/`nao_encontrado` |
| `GET /email/contas` | nenhum | 200 com contas ordenadas |

Toda escrita passa por `escrever` (`sistemas.py:71`), consumindo falha, aplicando efeito salvo o modo indisponível, aguardando 800 ms por padrão e registrando início/fim/status/efeito. `grava_e_falha` aplica a função e troca a resposta para 504; portanto um POST pode retornar 504 com efeito `criado`.

O sistema não cria duplicidade: a repetição dá 409 e o registro dá `ja_existia`. DELETE repetido dá 404 e `nao_encontrado`; isso pode ser tratado como estado já revogado, mas o resultado deve ser auditado.

Experimento observado: POST/POST/DELETE/DELETE produziram 201/409/204/404, efeitos `criado/ja_existia/removido/nao_encontrado`. Em `grava_e_falha`, o estado real precisa ser consultado antes de repetir.

