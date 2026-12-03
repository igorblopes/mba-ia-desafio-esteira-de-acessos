# 13. Análise dos testes fornecidos

Arquivo: `testes/test_sistemas.py`. Há uma fixture `cliente` que reduz `ESPERA_ESCRITA_MS` para 5 ms, chama `estado.reset()` antes/depois e usa `fastapi.testclient.TestClient`.

## Cobertura

1. e-mail recusa segunda criação;
2. GitHub retorna `ja_era_membro`;
3. chat sem chave duplica;
4. chat com mesma chave retorna registro anterior;
5. nuvem cria duas atribuições iguais;
6. `indisponivel` retorna 503 sem alterar estado;
7. `grava_e_falha` retorna 504 mas altera estado;
8. reset restaura estado inicial de Marcos/Priscila e limpa registro/falhas;
9. registro guarda chamada 503 sem efeito;
10. registro guarda requisição 422 inválida.

Os testes confirmam contratos implícitos importantes: o estado inicial esperado, listas de canais/papéis, efeitos administrativos, validação Pydantic, registro de chamadas inválidas e consumo de uma falha por chamada. Não cobrem o servidor MCP, paralelismo, modo lento, remoções após `grava_e_falha`, nor API/workflow inexistentes; essas lacunas foram cobertas por análise estática e experimentos deste passo.

Resultado executado com `uv run pytest -q`: **10 passed, 2 warnings**. Os testes não foram modificados.

