# 14. Paralelismo

Após plano validado, o admission workflow faz fan-out de quatro ramos independentes: e-mail, GitHub, chat e nuvem. Cada ramo processa seus recursos sequencialmente ou em lote conforme idempotência; os quatro ramos são iniciados pela mesma barreira e terminam em um join.

O join espera todos os resultados aplicáveis, inclusive reconciliações. A API não retorna conclusão antecipada. O critério de paralelismo é evidenciado por auditoria local e pelos timestamps de `/admin/registro` no ambiente de avaliação.

Se ADK não fornecer paralelismo confiável, `asyncio.gather` dentro do orquestrador determinístico é o fallback. O acesso ao banco deve ser curto para não serializar as escritas externas.

