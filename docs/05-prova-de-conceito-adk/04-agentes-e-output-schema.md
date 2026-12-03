# 04 — Agentes e output schema

`LlmAgent` aceita `model`, instruções, ferramentas e `output_schema`. A assinatura foi inspecionada no ADK 2.2.0. O POC de agente básico e o POC de saída estruturada foram bloqueados por falta de chave, então a serialização real de uma resposta Gemini ainda não foi validada.

Decisão provisória: o schema de negócio continua sendo validado depois da interpretação e antes de qualquer efeito. A ausência de `output_schema` validado não autoriza confiar no texto livre para decidir acesso.

