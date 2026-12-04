# Arquitetura da integração

Foi escolhida a abordagem B: código determinístico consulta o diretório por um adaptador MCP, sem expor ferramentas organizacionais ao agente. Isso favorece previsibilidade, auditabilidade, menor dependência de chamadas Gemini e reutilização por admissão, aprovação e desligamento.

O domínio conhece somente DiretorioGateway. O cliente MCP e o mapeamento ficam em infrastructure/mcp; nenhuma entidade importa o SDK.
