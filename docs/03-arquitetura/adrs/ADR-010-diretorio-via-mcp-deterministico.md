# ADR-010 — Diretório via MCP determinístico

- Status: Aceita
- Contexto: informações organizacionais precisam ser confirmadas sem autoridade do modelo.
- Decisão: consumidores usam DiretorioGateway; DiretorioMcpAdapter usa somente as quatro ferramentas oficiais por streamable HTTP; gestores são derivados de consultar_time e níveis de listar_cargos.
- Justificativa: reduz chamadas ao modelo, mantém validação determinística e preserva a fronteira oficial do diretório.
- Consequências: MCP é dependência externa; falhas técnicas precisam ser distinguidas de entidade inexistente; não há retry definitivo nesta etapa.
- Evidência: experimento real em experimentos/mcp/validar_diretorio.py e docs/09-integracao-mcp.
