# Hardening arquitetural

Não foram introduzidas novas camadas. O serviço de desligamento mantém decisão determinística, usa adapters para efeitos externos, estratégias resilientes para remoção e `asyncio.gather` para ramos independentes. O executor padrão da API continua pendente para os fluxos de admissão.
