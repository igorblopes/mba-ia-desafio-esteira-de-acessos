# 10. Riscos, ambiguidades e decisões pendentes

## Riscos técnicos

| ID | Causa/consequência | Prob. | Impacto | Mitigação futura | Etapa |
|---|---|---:|---:|---|---|
| R-01 | ADK 2.x pode não expor exatamente paralelismo/retomada esperados; workflow inviável. | M | A | Spike mínimo com Runner/App e documentação de limitação. | Passo 2/3 |
| R-02 | `RequestInput` em ramo paralelo pode bloquear irmãos ou não serializar pendência. | M | A | Prova de conceito com fan-out/join e pausa. | Passo 3 |
| R-03 | Sessões Runner/App/API podem perder estado após restart. | M | A | Persistência externa e teste C-07 antes do restante. | Passo 3 |
| R-04 | Extração estruturada Gemini troca cargo/nível ou retorna vazio. | M | A | Schema, validação MCP, perguntas sem inventar e modelo escolhido por medição. | Passo 2/3 |
| R-05 | Cota/latência Gemini esgota durante desenvolvimento/avaliação. | M | M | Medir latência, separar modelo de desenvolvimento e validação, sem fixar escolha agora. | Passo 2 |
| R-06 | Normalização de nomes produz e-mail incorreto. | M | A | Função determinística e casos de acento/nomes compostos. | Passo 3 |
| R-07 | Chave de chat instável gera registro novo. | M | A | Derivar chave estável por operação lógica e persistir intenção. | Passo 3 |
| R-08 | Retry da nuvem após `grava_e_falha` duplica papel. | A | A | Consultar por email, reconciliar atributos e só repetir se ausente. | Passo 3 |
| R-09 | Paralelismo aparente vira fila por executor/configuração. | M | A | Comparar timestamps do registro em cenário real. | Passo 3 |
| R-10 | Auditoria por plugin não enxerga saída do agente. | M | M | Registrar eventos explícitos de extração e chamadas. | Passo 3 |
| R-11 | Resposta humana é processada duas vezes ou pendência antiga aceita. | M | A | Estado transacional, consumo atômico e 409. | Passo 3 |
| R-12 | Revogação não descobre todos os canais/papéis ou remove terceiro. | M | A | Enumerar estado/política e filtrar por e-mail; tratar 404. | Passo 3 |

Probabilidade/impacto são estimativas de planejamento, não requisitos quantitativos do desafio. R-01–R-05 e R-07–R-12 são riscos técnicos identificados no enunciado; sua probabilidade é hipótese a validar.

## Ambiguidades e decisões pendentes

| ID | Ambiguidade | Impacto | Recomendação preliminar | Quando decidir |
|---|---|---|---|---|
| D-01 | Modelo Gemini exato não é definido; limites variam. | Custo, cota e latência. | Medir candidatos no Google AI Studio; fixar só depois. | Passo 2 |
| D-02 | Biblioteca web e formato de persistência não são prescritos. | Integração Runner/API e restart. | Escolher a menor solução durável compatível. | Passo 3 |
| D-03 | Campos adicionais da pendência de aprovação são livres. | Compatibilidade e UX do RH. | Usar gestor e lista de sensíveis com nomes estáveis. | Passo 3 |
| D-04 | Estratégia exata de retry/backoff não é prescrita. | Tempo e segurança de reconciliação. | Consultar antes de repetir operações ambíguas; limites internos documentados. | Passo 3 |
| D-05 | Como o agente divide validação MCP e código não é prescrito. | Robustez e custo de modelo. | Manter decisão crítica validada em código, independentemente do agente. | Passo 2/3 |
| D-06 | “Todos os canais/papéis que aparecem na política” exige mapeamento de recursos. | Completude do desligamento. | Derivar recursos da política e confirmar estado dos simuladores. | Passo 3 |
| D-07 | Estado interno adicional não é definido pelo contrato. | Recuperação e observabilidade. | Manter estados internos privados; expor somente três estados oficiais. | Passo 3 |
| D-08 | Formato livre de `criados`/`revogados` permite várias representações. | Consumidores e auditoria. | Identificar sempre sistema e recurso, sem ampliar campos obrigatórios. | Passo 3 |

Nenhuma recomendação acima é requisito obrigatório até ser validada contra o enunciado e os simuladores no passo de engenharia reversa.

