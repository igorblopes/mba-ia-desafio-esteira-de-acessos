# Defeitos e regressões

| ID | Defeito | Impacto | Estado |
|---|---|---|---|
| V28-001 | Instância padrão da API não compõe workflow_executor | bloqueia POST /pedidos e os doze passos | aberto |
| V28-002 | Gemini não foi executado sem credencial local no clone | bloqueia validação real do agente | aberto |

Regressão de código: 10 testes passaram. Não houve correção funcional nesta etapa, pois corrigir a composição do executor alteraria o comportamento e exigiria nova homologação completa.
