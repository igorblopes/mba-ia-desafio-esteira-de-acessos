# 17. Auditoria e observabilidade

Eventos append-only por pedido: recebido, estrutura extraída, consulta MCP, pergunta, resposta, plano calculado, operação iniciada, resposta externa, reconciliação, decisão gestor, transição e conclusão. Cada evento tem id, timestamp UTC, etapa, detalhe sanitizado e correlation id.

Auditoria de negócio persiste em SQLite e não depende de hooks ADK. Hooks/plugins podem enriquecer eventos de agente, mas a aplicação registra explicitamente a saída estruturada, pois o Passo 2 mostrou que plugin pode não enxergar saída de nó.

Não registrar chave Gemini, headers secretos ou texto desnecessário. A trilha deve conter pedido estruturado, perguntas/respostas, decisão e cada chamada com resultado.

