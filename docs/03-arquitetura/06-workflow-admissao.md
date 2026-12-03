# 6. Workflow de admissão

1. Interpretar e validar pessoa, time, cargo e nível via MCP.
2. Gerar e-mail canônico em código.
3. Ler política configurada, unir camadas e deduplicar.
4. Classificar sensíveis e resolver gestor pelo time.
5. Criar operações duráveis para cada acesso, com `operation_id` estável.
6. Executar não sensíveis em quatro adaptadores paralelos; cada adapter pode ter zero ou mais recursos.
7. Só devolver pendência de aprovação após todos os não sensíveis estarem confirmados.
8. Persistir pendência sensível e estado público `aguardando_resposta`.
9. Na retomada, consumir pendência atomicamente; não reexecutar operações concluídas.
10. Aprovação executa apenas sensíveis; recusa marca-os como recusados sem falha.
11. Consolidar, verificar política e persistir `concluido`.

A espera de aprovação é logicamente independente da execução não sensível. Se ADK não sustentar pausa de ramo sem bloquear irmãos, o serviço conclui a fase não sensível antes de persistir a pendência e retoma por comando HTTP; isso preserva o comportamento oficial.

