# 19. Estrutura proposta do projeto

```text
src/esteira_acessos/
├── api/              # rotas e DTOs públicos
├── agents/           # agente ADK e schemas de interpretação
├── workflows/        # admissão, desligamento, orquestração
├── domain/           # entidades, invariantes, política pura
├── application/      # casos de uso e portas
├── infrastructure/
│   ├── mcp/          # cliente do diretório
│   ├── gateways/     # HTTP dos quatro sistemas
│   └── persistence/  # SQLite/repositórios
├── resilience/       # retry/reconciliação
├── observability/    # auditoria/logging
└── config/           # ambiente e limites
```

Dependências permitidas: API → application; application → domain/ports; infrastructure → ports/domain DTOs. Proibidas: domínio → FastAPI/ADK/httpx; qualquer módulo da solução → `nimbus`; agente → gateways de escrita.

O layout é proposta para Passo 4; nenhum diretório ou código funcional foi criado nesta etapa.

