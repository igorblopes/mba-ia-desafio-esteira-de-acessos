# Arquitetura do agente

Há um único agente, interpretador_rh, construído com LlmAgent. Ele recebe texto ou resposta complementar, produz PedidoInterpretado e não possui tools.

O fluxo futuro será agente → schema → validação estrutural → domínio → MCP/política. O agente não confirma diretório, não calcula acessos, não aprova e não executa efeitos.
