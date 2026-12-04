# Integração MCP

O validador depende do protocolo `DiretorioGateway`, implementado por `DiretorioMcpAdapter`. Não lê `dados/diretorio.json`, não mantém catálogo local e não substitui entidades inexistentes. Comparações de cargo e nível normalizam acentos, espaços e hífens somente para localizar o valor retornado pelo MCP.
