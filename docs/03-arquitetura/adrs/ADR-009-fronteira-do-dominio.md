# ADR-009 — Fronteira do domínio e contratos internos

- Status: Aceita
- Contexto: a implementação começa pelo núcleo, antes da persistência, agentes, workflows e adaptadores.
- Decisão: modelos e invariantes ficam em src/esteira_acessos/domain; portas assíncronas ficam em application/contracts.py; schemas de transporte ficam em agents, workflows e api.
- Consequências: o domínio pode ser validado sem ADK ou infraestrutura; mapeamentos entre contratos ficam explícitos; o layout src requer configuração de empacotamento quando a aplicação executável for introduzida.
- Evidência: docs/06-dominio e experimentos/dominio/validar_dominio.py.
- Limites: invariantes distribuídas, consumo durável, política efetiva e efeitos externos ainda dependem dos passos seguintes.
