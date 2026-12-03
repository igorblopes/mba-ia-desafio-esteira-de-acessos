# 6. Contratos e integrações

## Sistemas externos simulados

| Sistema | Consulta | Escrita/remoção | Repetição e falhas | Implicação |
|---|---|---|---|---|
| E-mail | `GET /email/contas` | `POST /email/contas` → 201/409; `DELETE /email/contas/{email}` → 204/404 | Não duplica criação; escrita pode 503/504 | Consultar/reconciliar e tratar 409/404 de modo idempotente. |
| GitHub | `GET /github/times/{time}/membros` | `PUT /github/times/{time}/membros/{email}` → 200 com `ja_era_membro`; DELETE → 204 | PUT é naturalmente repetível; falhas podem ocorrer | Registrar se já existia e não confundir com novo efeito. |
| Chat | `GET /chat/canais/{canal}/membros` | `POST /chat/canais/{canal}/membros`, `DELETE .../{email}` | POST duplica sem `Idempotency-Key`; chave repetida retorna 200 anterior; DELETE remove todos | Chave estável por pedido/pessoa/canal; nunca POST cego. |
| Nuvem | `GET /nuvem/papeis?email=...` | `POST /nuvem/papeis`; `DELETE /nuvem/papeis/{id}` | POST sempre cria novo, sem idempotência; DELETE por id | Consultar atribuições e reconciliar efeito ambíguo antes de retry. |

Modos administrativos: `indisponivel` (503 sem efeito), `grava_e_falha` (efeito e 504), `lento`, `nenhum`; aplicam-se a escritas, inclusive remoções, não a consultas. `POST /admin/reset`, `POST /admin/falhas`, `GET /admin/registro` e `GET /admin/estado?email=...` são ferramentas do avaliador, não rotas obrigatórias da API da solução.

## Diretório MCP

Servidor em `http://localhost:8765/mcp`, somente leitura, com `listar_times`, `consultar_time`, `listar_cargos`, `consultar_colaborador`. Toda consulta é registrada em `var/diretorio-consultas.log`. A solução não pode ler `dados/diretorio.json` diretamente nem importar `nimbus`.

## API obrigatória

### `POST /pedidos`

Entrada: `{"texto": "..."}`. Saída 201 com `pedido_id`, `situacao`, `pendencia`; quando concluído, o mesmo objeto completo do GET. Pendência de dado: `id`, `tipo: dado_faltante`, `mensagem`. Pedido incompleto não escreve nos sistemas.

### `POST /pedidos/{pedido_id}/respostas`

Entrada: `{"pendencia_id":"...", "resposta": {"texto":"..."}}` para dados; aprovação: `{"aprovado": true|false}`. Retorna 200 com o objeto do pedido; pendência inexistente ou já consumida retorna 409; pedido inexistente retorna 404.

### `GET /pedidos/{pedido_id}`

Retorna 200 com exatamente os campos públicos: `pedido_id`, `situacao`, `pendencia`, `pedido`, `acessos`. `pedido` é estruturado; `acessos` contém `criados` e `revogados`. 404 se inexistente.

### `GET /pedidos/{pedido_id}/trilha`

Retorna 200 com lista ordenada de itens com horário, etapa e detalhe; deve incluir extração, perguntas/respostas, decisão e chamadas externas com resultados. 404 se inexistente.

## Máquina de estados conceitual

`novo → processando → aguardando_resposta → processando → concluido`.

Qualquer erro não recuperável pode levar a `falhou`; falhas transitórias devem permanecer internas ao processamento e ser reconciliadas. `aguardando_resposta` é o único estado público de espera; a pendência é consumida uma vez. Estados internos como `provisionando`, `reconciliando` e `revogando` são permitidos, mas não devem ser expostos como novos estados públicos.

