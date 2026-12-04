# Passo 25 — Validação adversarial

Status: **PARCIALMENTE CONCLUÍDO**.

Foram confrontados os adaptadores, o executor resiliente e os simuladores Nimbus. O experimento de chat recuperou três `503` com quatro tentativas e um único registro. O experimento de nuvem recebeu `504` após efeito, reconciliou por consulta e não repetiu o POST. Quatro escritas lentas iniciaram juntas e demonstraram sobreposição temporal.

Os cenários oficiais completos de Carla e Renata pela API permanecem bloqueados pela ausência do executor de admissão na composição padrão, já registrada no Passo 24. Não foi antecipado o Passo 26.

Índice: [plano](01-plano-de-validacao.md). Evidências: [evidencias](evidencias/README.md).
