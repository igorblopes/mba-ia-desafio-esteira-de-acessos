# 1. Estrutura do repositório

## Árvore comentada

```text
.
├── README.md                 # enunciado oficial; será substituído somente em etapa posterior
├── pyproject.toml            # pacote, dependências, scripts e pytest
├── uv.lock                   # resolução congelada do ambiente base
├── dados/
│   ├── politica.json         # entradas da política de acessos
│   └── diretorio.json        # referência do diretório, lida pelo servidor MCP
├── nimbus/
│   ├── __init__.py
│   ├── estado.py             # estado em memória e composição da política
│   ├── sistemas.py           # FastAPI dos quatro simuladores e /admin
│   ├── diretorio_mcp.py      # FastMCP somente leitura
│   └── verificar.py          # CLI de conferência oficial
└── testes/
    └── test_sistemas.py      # 10 testes dos simuladores
```

## Fronteira fornecido × a desenvolver

`dados/`, `nimbus/` e `testes/` são fornecidos e protegidos. O pacote `nimbus/` é implementação dos sistemas externos, não biblioteca da futura solução; inclusive importa seus próprios módulos internamente. A solução posterior deverá viver fora dele, consultar o diretório por MCP e chamar os simuladores por HTTP. O repositório-base não possui agente, workflow, API em 8000, persistência de pedidos ou auditoria de pedidos.

## Componentes relevantes

| Caminho | Principais símbolos | Responsabilidade |
|---|---|---|
| `nimbus/estado.py` | `Estado`, `calcular_acessos`, `registrar`, `consolidado` | estado inicial, política, sequenciamento, falhas e registro |
| `nimbus/sistemas.py` | `escrever`, `ler`, rotas FastAPI | contratos e efeitos dos quatro sistemas |
| `nimbus/diretorio_mcp.py` | `listar_times`, `consultar_time`, `listar_cargos`, `consultar_colaborador` | interface MCP e log de consultas |
| `nimbus/verificar.py` | `validar`, `acessos_esperados`, `acessos_encontrados`, `main` | comparação de estado com política |
| `testes/test_sistemas.py` | fixtures e 10 testes | contratos implícitos dos simuladores |

## Integridade

O commit acima é a referência da cópia analisada. Nesta etapa foram criados apenas documentos em `docs/02-engenharia-reversa/`; não houve alteração nas pastas protegidas, no `pyproject.toml`, no README original ou no verificador.

