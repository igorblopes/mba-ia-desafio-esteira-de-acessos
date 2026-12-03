# 8. Modelagem conceitual do domínio

| Elemento | Identidade/atributos | Invariante e persistência |
|---|---|---|
| Pedido | `pedido_id`, texto, tipo, situação | agregado raiz; um estado público |
| Pedido estruturado | tipo, pessoa, time, cargo, nível canônicos | nulos somente antes de esclarecimento |
| Perfil | e-mail, ids do diretório | e-mail estável |
| Recurso | sistema + recurso canônico | chave lógica única |
| Plano | recursos esperados/não sensíveis/sensíveis | deduplicado |
| Operação | `operation_id`, recurso, ação, status, tentativas | uma operação lógica por efeito |
| Pendência | id, tipo, mensagem, gestor, payload, status | pertence a um pedido; consumo único |
| Resposta humana | pendência, payload, momento | aceita uma vez |
| Decisão gestor | aprovado, gestor, sensíveis | somente para pendência aprovação |
| Sessão | `session_id`, runner/contexto | não substitui agregado de negócio |
| Evento auditoria | id, pedido, etapa, timestamp, detalhe | append-only, ordenado |

Identificadores: UUID para pedido/sessão/pendência/operação; acesso lógico `sistema:recurso:email`; chave de chat derivada de `pedido_id:operation_id`; nunca mudar em retry ou retomada. Atribuição cloud mantém id externo em metadado da operação.

