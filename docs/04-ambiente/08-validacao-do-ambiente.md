# 8. Validação do ambiente

| Verificação | Resultado observado |
|---|---|
| `uv sync` | executado anteriormente com sucesso |
| `uv sync --locked` | executado com sucesso após a configuração |
| ADK | `google-adk==2.2.0` instalado e importado com sucesso |
| Sistemas Nimbus | executado no Passo 2; entry points preservados |
| MCP | executado no Passo 2; consultas e log confirmados |
| Reset/estado/verificador | executados no Passo 2, código 0 para colaboradores |
| Testes | 10 passed no Passo 2 |
| Clone limpo | commit `2e27359`; `uv sync --locked`, imports, verificador e 10 testes passaram; serviços, reset e MCP validados |

Os itens pendentes serão executados antes do commit/publicação. Não se declara ainda ambiente concluído.

