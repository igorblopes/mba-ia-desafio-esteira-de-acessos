# 3. Requisitos funcionais

| ID | Requisito | RN/G | Critério de aceite |
|---|---|---|---|
| RF-001 | Receber `POST /pedidos` com texto livre. | RN-001 | Retorna 201 e objeto oficial. |
| RF-002 | Interpretar tipo, pessoa, time, cargo e nível. | RN-001–003 | Pedido estruturado aparece no GET/trilha. |
| RF-003 | Consultar o diretório via MCP para validar entidades. | RN-002–003 | Consultas aparecem no log MCP. |
| RF-004 | Criar pendência `dado_faltante` quando informação faltar. | RN-002 | 202 implícito pelo contrato: situação aguardando, sem acessos. |
| RF-005 | Rejeitar valor inexistente e perguntar novamente. | RN-002 | Rodrigo permanece aguardando para Jurídico e conclui após Dados. |
| RF-006 | Calcular acessos em código a partir da política. | RN-005–006/G1 | Verificador 0 nos cenários de admissão. |
| RF-007 | Classificar acessos sensíveis e identificar gestor. | RN-006–008/G2 | Pendência de aprovação contém gestor e recursos. |
| RF-008 | Provisionar não sensíveis sem bloquear na aprovação. | RN-009/G2 | Beatriz tem não sensíveis, mas não os dois sensíveis. |
| RF-009 | Suspender workflow numa aprovação e retomá-lo por resposta. | RN-010–012/G2 | Reinício mantém pendência; aprovação cria sensíveis. |
| RF-010 | Aceitar aprovação/recusa pela rota de respostas. | RN-010–011 | Aprovação/recusa produz estado correto. |
| RF-011 | Consumir pendência uma vez. | RN-011 | Segunda resposta da mesma pendência retorna 409. |
| RF-012 | Provisionar e reconciliar e-mail, GitHub, chat e nuvem. | RN-013–015/G3–G4 | Sem duplicados; chamadas sobrepostas. |
| RF-013 | Tratar indisponibilidade e `grava_e_falha` sem perder acesso. | RN-013–014 | Renata conclui com uma ocorrência por recurso. |
| RF-014 | Receber desligamento e localizar acessos da pessoa. | RN-003/RN-016 | Pedido estruturado e revogações auditadas. |
| RF-015 | Revogar todos os acessos da pessoa nos quatro sistemas. | RN-016–017/G5 | Verificador `--desligado` 0. |
| RF-016 | Insistir nas remoções após falhas transitórias. | RN-016/G5 | Priscila conclui com e-mail indisponível. |
| RF-017 | Expor `GET /pedidos/{id}` com estado público e acessos. | RN-001–012 | 200/404 e cinco campos oficiais. |
| RF-018 | Expor `GET /pedidos/{id}/trilha`. | RN-018 | 200/404, lista ordenada com etapas e detalhes. |
| RF-019 | Persistir pedidos, pendências, respostas e trilha entre reinícios. | RN-012/RN-018 | Tiago é retomado após reinício. |
| RF-020 | Registrar resultado de cada chamada externa. | RN-013–018 | Trilha contém chamadas/resultados; registro confirma efeitos. |

## Contrato funcional público

Os estados são `aguardando_resposta`, `concluido` e `falhou`. Pendência é `null` quando não há espera; tipos são `dado_faltante` e `aprovacao`. Os itens de `criados` e `revogados` têm formato livre, mas identificam sistema e recurso. Não se acrescentam estados públicos ou campos obrigatórios além do contrato.

