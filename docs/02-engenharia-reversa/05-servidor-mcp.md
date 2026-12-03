# 5. Servidor MCP

Implementação: `nimbus/diretorio_mcp.py`, FastMCP (`mcp.server.fastmcp.FastMCP`), transporte `streamable-http`, host `127.0.0.1`, porta `8765`, caminho `/mcp`. `main()` inicia com `mcp.run(transport="streamable-http")`.

## Ferramentas

| Nome | Entrada | Saída | Erros/limitações | Uso futuro |
|---|---|---|---|---|
| `listar_times` | nenhum | `{times:[{id,nome,gestor}]}` | não há filtro; lista completa | resolver time/gestor |
| `consultar_time` | `nome_ou_id: string` obrigatório | encontrado `true` + registro; ou `{encontrado:false}` | entidade inexistente não é erro HTTP; normaliza acentos/case | validar time e gestor |
| `listar_cargos` | nenhum | `{cargos:[{id,nome}], niveis:[...]}` | lista completa | validar cargo e nível |
| `consultar_colaborador` | `nome_ou_email: string` obrigatório | encontrado `true` + colaborador; ou `{encontrado:false}` | somente ativos/dados do arquivo; mesma normalização | validar admissão/desligamento |

## Registro de consultas

`_registrar_consulta` cria `var/` e acrescenta uma linha com timestamp local ISO em milissegundos, nome da ferramenta e JSON dos argumentos. `_diretorio` chama `carregar_json(CAMINHO_DIRETORIO)` no servidor; o cliente não deve reproduzir essa leitura.

## Experimentação

O cliente MCP streamable HTTP conectou-se ao endpoint e listou as quatro ferramentas. Foram executadas consultas válidas (`listar_times`, `consultar_time("RÍSCO")`, `listar_cargos`, `consultar_colaborador("Marcos Vieira")`) e inválidas (`consultar_time("Jurídico")`, colaborador inexistente, Sofia como colaboradora). Resultados inválidos foram respostas estruturadas `encontrado: false`, não exceções. O log confirmou uma linha por chamada, incluindo os argumentos.

