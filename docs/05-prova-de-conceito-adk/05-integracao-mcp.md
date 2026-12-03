# 05 — Integração MCP

POC validado contra o servidor local `nimbus-diretorio` em `http://127.0.0.1:8765/mcp`. Foram descobertas e chamadas as ferramentas `listar_times`, `consultar_time`, `listar_cargos` e `consultar_colaborador`.

Resultados observados: colaborador e time válidos retornaram dados; consulta de time inexistente retornou resposta negativa controlada; o log do diretório registrou as consultas. O cliente deve tratar MCP como dependência externa não confiável, com timeout, erro explícito e nenhuma autorização implícita.

Referência de protocolo: [Model Context Protocol](https://modelcontextprotocol.io/).

