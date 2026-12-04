# Correlação de identidades

O `pedido_id` é a chave principal. Eventos ADK usam sessão, invocação e
execução quando disponíveis; eventos humanos usam `pendencia_id`; operações
usam `operacao_id`, `tentativa_id` e número da tentativa. Retomadas preservam o
pedido e podem possuir nova invocação técnica.
