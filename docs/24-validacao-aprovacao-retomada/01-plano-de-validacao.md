# Plano de validação

O escopo cobre aprovação explícita, suspensão por `RequestInput`, persistência de pedido/sessão/pendência/checkpoint, retomada após reinício real e proteção contra replay. Não cobre a validação adversarial do Passo 25 nem o hardening do Passo 26.

Critério de aceite desta etapa: somente declarar concluído após a recusa real de Beatriz, o reinício real de Tiago, a aprovação pós-reinício e o replay HTTP 409 pela API oficial. Como esses cenários dependem da composição ainda ausente, o resultado é parcial.
