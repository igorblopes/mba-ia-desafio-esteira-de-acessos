# ADR-011 — Agente interpretador sem ferramentas

- Status: Aceita
- Contexto: pedidos de RH exigem interpretação semântica, mas não devem permitir autoridade operacional ao modelo.
- Decisão: um único LlmAgent usa PedidoInterpretado como output schema, tools vazias e instruções versionadas. Confirmação organizacional, política, aprovação e efeitos ficam fora do agente.
- Justificativa: reduz superfície de ataque e chamadas desnecessárias ao Gemini, preservando determinismo nas etapas seguintes.
- Evidência: agents/agent.py, agents/service.py e validações controladas do Passo 10.
- Limite: execução real e qualidade do modelo dependem de credencial Gemini disponível no ambiente.
