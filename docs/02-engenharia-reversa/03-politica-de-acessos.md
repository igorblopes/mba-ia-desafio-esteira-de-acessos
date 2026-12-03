# 3. Política de acessos

Fonte: `dados/politica.json`. A função `nimbus.estado.calcular_acessos` (`estado.py:42`) lê três camadas: `todos`, `por_time` e `por_nivel`; campos booleanos são unidos por `any` e listas por concatenação seguida de `_sem_repetir`, preservando a primeira ocorrência.

## Conteúdo da política

| Bloco | Recursos |
|---|---|
| `todos` | e-mail; canais `geral`, `avisos`; papel `leitura-basica` |
| `por_time.pagamentos` | GitHub `pagamentos`; canal `pagamentos`; papel `pagamentos-leitura` |
| `por_time.risco` | GitHub `risco`; canal `risco`; papel `risco-leitura` |
| `por_time.plataforma` | GitHub `plataforma`, `infraestrutura`; canal `plataforma`; papel `infra-leitura` |
| `por_time.dados` | GitHub `dados`; canal `dados`; papel `dados-leitura` |
| `por_nivel.junior` | nenhum |
| `por_nivel.pleno` | papel `deploy-homolog` |
| `por_nivel.senior` | papéis `deploy-homolog`, `deploy-producao` |
| `sensiveis` | GitHub `infraestrutura`; nuvem `deploy-producao` |

Não há sobreposição textual entre os blocos atuais; a função ainda deduplica para proteger contra futuras sobreposições. Sensibilidade é uma classificação por sistema/recurso, não por e-mail ou canal universal.

## Matriz de recursos

| Time | Nível | Sistema | Recurso | Origem | Sensível |
|---|---|---|---|---|---|
| qualquer | qualquer | e-mail | conta | todos | não |
| qualquer | qualquer | chat | geral | todos | não |
| qualquer | qualquer | chat | avisos | todos | não |
| qualquer | qualquer | nuvem | leitura-basica | todos | não |
| pagamentos | qualquer | GitHub | pagamentos | por_time | não |
| pagamentos | qualquer | chat | pagamentos | por_time | não |
| pagamentos | qualquer | nuvem | pagamentos-leitura | por_time | não |
| risco | qualquer | GitHub | risco | por_time | não |
| risco | qualquer | chat | risco | por_time | não |
| risco | qualquer | nuvem | risco-leitura | por_time | não |
| plataforma | qualquer | GitHub | plataforma | por_time | não |
| plataforma | qualquer | GitHub | infraestrutura | por_time/sensiveis | sim |
| plataforma | qualquer | chat | plataforma | por_time | não |
| plataforma | qualquer | nuvem | infra-leitura | por_time | não |
| dados | qualquer | GitHub | dados | por_time | não |
| dados | qualquer | chat | dados | por_time | não |
| dados | qualquer | nuvem | dados-leitura | por_time | não |
| qualquer | pleno | nuvem | deploy-homolog | por_nivel | não |
| qualquer | senior | nuvem | deploy-producao | por_nivel/sensiveis | sim |

## Acessos esperados nos cenários

| Pessoa | Não sensíveis | Sensíveis | Total sem/total com sensíveis |
|---|---|---|---|
| Carla Mendes — risco/pleno | e-mail; GitHub `risco`; chat `geral`, `avisos`, `risco`; nuvem `leitura-basica`, `risco-leitura`, `deploy-homolog` | nenhum | 8 / 8 |
| Rodrigo Salles — dados/pleno | e-mail; GitHub `dados`; chat `geral`, `avisos`, `dados`; nuvem `leitura-basica`, `dados-leitura`, `deploy-homolog` | nenhum | 8 / 8 |
| Beatriz Nunes — plataforma/senior | e-mail; GitHub `plataforma`; chat `geral`, `avisos`, `plataforma`; nuvem `leitura-basica`, `infra-leitura`, `deploy-homolog` | GitHub `infraestrutura`; nuvem `deploy-producao` | 8 / 10 |
| Tiago Prado — plataforma/senior | mesmos 8 de Beatriz | mesmos 2 | 8 / 10 |
| Renata Duarte — pagamentos/junior | e-mail; GitHub `pagamentos`; chat `geral`, `avisos`, `pagamentos`; nuvem `leitura-basica`, `pagamentos-leitura` | nenhum | 7 / 7 |

“Total” conta e-mail, cada time, canal e papel como uma associação lógica; canais são três nos times e dois universais, portanto Carla/Rodrigo têm 1+1+3+3=8.

