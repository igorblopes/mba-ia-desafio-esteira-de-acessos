# Passo 13 — Resiliência e idempotência

Esta etapa centraliza retry limitado, backoff, persistência de tentativas e reconciliação determinística. O executor não interpreta pedidos nem escolhe acessos.

Status: **parcialmente concluído**. Os mecanismos centrais e os cenários críticos do simulador foram validados; a integração aos nós de provisionamento e ao grafo permanece futura.

Código principal: `src/esteira_acessos/application/resilience/`. Evidências sanitizadas: `evidencias/execucao.json`.
