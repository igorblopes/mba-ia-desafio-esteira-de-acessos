# Passo 12 — Adaptadores HTTP

Implementação assíncrona dos quatro adaptadores dos simuladores Nimbus. O domínio conhece apenas os gateways da aplicação; HTTP, URLs e status ficam em `infrastructure/http`.

Status: **parcialmente concluído**. Os adaptadores e classificações foram implementados e validados contra o simulador oficial. Retentativas, reconciliação e idempotência distribuída permanecem para o Passo 13.

- [Arquitetura](01-arquitetura-das-integracoes.md)
- [Cliente e configuração](02-cliente-http-e-configuracao.md)
- [Evidências](evidencias/execucao.json)
