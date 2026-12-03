# 14. Experimentos e evidências

## Ambiente e restauração

Foram usados somente os serviços locais em `127.0.0.1:8100` e `127.0.0.1:8765/mcp`. Cada grupo começou com `POST /admin/reset`; os experimentos negativos foram limpos; ao final, outro reset restaurou o estado e Marcos voltou a apresentar seus quatro grupos de acesso esperados.

## Resumo

| Grupo | Objetivo | Resultado |
|---|---|---|
| A | reset e estado inicial | Marcos e Priscila conforme dados dos testes |
| B | e-mail repetido/removido | 201, 409, 204, 404; sem duplicidade |
| C | GitHub repetido/removido | 200/`ja_era_membro` falso/verdadeiro; DELETE 204/204 |
| D | chat mesma chave e chaves diferentes | mesma chave 1 registro; chaves diferentes 2 e efeito `duplicado` |
| E | nuvem repetida e remoção por id | dois ids para mesmo papel, ambos removidos |
| F | indisponibilidade | 503 sem efeito; próxima tentativa 201 |
| G | grava e falha | 504 com estado real criado e efeito `criado` |
| H | lentidão | escrita 201 em aproximadamente 1,02 s com `ms=200` |
| I | paralelismo | quatro escritas 201/200/201/201 com intervalos sobrepostos |

Foram planejados/executados 9 grupos; 9 tiveram resultado válido após correção de uma chamada exploratória inicial que usou método HTTP incorreto no ramo GitHub. Essa chamada retornou 405 e não foi usada como evidência do comportamento do sistema.

## Evidências MCP

Cliente MCP streamable HTTP inicializou sessão, listou as quatro ferramentas e executou consultas válidas e inválidas. `consultar_time("RÍSCO")` retornou `risco`; `consultar_time("Jurídico")` retornou `encontrado:false`; `consultar_colaborador("Marcos Vieira")` retornou `c1`; Sofia não foi encontrada como colaboradora. `var/diretorio-consultas.log` recebeu timestamp, ferramenta e argumentos para cada chamada.

## Evidência de paralelismo

Na execução concorrente correta, e-mail começou `22:27:40.024`, GitHub `.027`, chat `.028`, nuvem `.028`; os quatro terminaram entre `.825` e `.826`. Como cada escrita demora cerca de 800 ms, os intervalos se sobrepõem de forma inequívoca.

## Limitações

Não foram testados workflows da solução, restart durante criação, nem integração ADK/MCP definitiva, pois não existem no repositório-base e são escopo posterior. Não foi fabricada evidência para esses itens.

