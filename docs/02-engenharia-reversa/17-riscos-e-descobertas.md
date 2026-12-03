# 17. Riscos e descobertas

## Hipóteses confirmadas ou ajustadas do Passo 1

| Item | Situação e evidência |
|---|---|
| Falha sem efeito × após efeito | Confirmada: 503/`nenhum` versus 504 com efeito `criado`; `sistemas.py:71-106`, testes e experimento G. |
| Chat exige chave estável | Confirmada: mesma chave retornou registro anterior; chaves diferentes criaram dois registros. |
| Nuvem não tem idempotência | Confirmada: dois POSTs geraram ids distintos e efeito `duplicado`. |
| GitHub é naturalmente idempotente | Confirmada por conjunto e `ja_era_membro`. |
| Paralelismo pode ser comprovado por timestamps | Confirmada: quatro intervalos sobrepostos no experimento I. |
| MCP registra cada consulta | Confirmada no log `var/diretorio-consultas.log`. |
| Estado inicial é em memória | Confirmada em `Estado.reset`; restart de serviço perderia estado dos simuladores, embora isso não seja o restart da API avaliado. |

## Novos riscos

1. O processo do simulador reiniciado perde estado; a solução não pode confundir isso com persistência da API.
2. `DELETE` de chat remove todos os registros daquele e-mail no canal; é poderoso e deve ser restrito ao recurso lógico correto.
3. O diretório normaliza entrada, mas devolve ids canônicos; a solução deve persistir o id, não a redação do RH.
4. A função de falha consome contador no início da escrita; chamadas concorrentes podem consumir falhas em ordem não determinística.
5. O registro é memória do simulador e não substitui a auditoria persistente por pedido.

## Divergências/limitações documentadas

O enunciado descreve os contratos de forma resumida; o código acrescenta validação 422, rotas administrativas `GET /admin/falhas`, registros de requisições inválidas e campos estruturados. Esses comportamentos são complementares dos simuladores, não mudanças no contrato obrigatório da futura API. O código dos testes usa `httpx`/Starlette com warnings de depreciação; não impediu execução.

## Rastreamento para o Passo 3

- G1/RN-005: política deve ser reimplementada/consumida pela solução sem importar `nimbus.estado`.
- G2/RF-009: persistir pendência e consumo único; gestor vem do MCP.
- G3/RF-013: reconciliar 504 antes de repetir, especialmente nuvem.
- G4/RF-012: fan-out real para quatro adaptadores e junção após todos.
- G5/RF-015/016: enumerar recursos por pessoa, remover por ids/escopos e repetir falhas.
- RNF-006/RF-019: persistência da API é necessária, pois simuladores não persistem em disco.
- RT-006/009/010: MCP é a única porta do diretório; pacote `nimbus` permanece externo.

## Respostas à auditoria final

1. A política e todos os acessos dos cinco cenários são conhecidos.
2. As quatro consultas MCP foram conectadas e validadas.
3. Os contratos e repetições dos quatro sistemas foram exercitados.
4. 503 sem efeito e 504 após gravação foram comprovados.
5. Operações seguras e condicionais estão na matriz de idempotência.
6. Chat e nuvem têm riscos de duplicidade demonstrados.
7. Consultas de estado e efeitos do registro sustentam reconciliação futura.
8. Sobreposição é calculada por `inicio/fim` e foi observada.
9. Argumentos e saídas do verificador estão documentados.
10. `admin/estado` e verificador detectam remanescentes.
11. Conclusões práticas têm resultados observados; limitações foram marcadas.
12. Git confirmou arquivos protegidos sem alterações.
13. Permanecem decisões de ADK/persistência/integração, para o Passo 3.
14. A documentação fornece contratos, dados, riscos e evidências suficientes para iniciar a definição arquitetural.

