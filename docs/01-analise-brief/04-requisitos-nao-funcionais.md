# 4. Requisitos não funcionais

| ID | Requisito | Evidência |
|---|---|---|
| RNF-001 | Confiabilidade: concluir quando as falhas previstas forem transitórias. | Cenários 8–10. |
| RNF-002 | Resiliência: tratar 503, 504 e lentidão sem perder o objetivo. | Registro e verificador. |
| RNF-003 | Idempotência: nenhuma escrita deve produzir acesso duplicado. | Zero efeitos `duplicado`; chat/cloud consolidados. |
| RNF-004 | Reconciliação: diferenciar falha sem efeito de efeito gravado antes do erro. | Cenário 8. |
| RNF-005 | Concorrência: quatro sistemas de admissão devem ter intervalos sobrepostos. | `GET /admin/registro`. |
| RNF-006 | Persistência: pendência e trilha sobrevivem ao reinício da API. | Cenários 7 e 11. |
| RNF-007 | Consistência: estado final corresponde à política ou a recusa sensível. | Verificador. |
| RNF-008 | Auditabilidade: pedido, perguntas, respostas, decisão e chamadas têm histórico ordenado. | Trilha por pedido. |
| RNF-009 | Segurança de credenciais: nenhuma chave no Git; `.env` externo. | Cenários 1 e 12. |
| RNF-010 | Reprodutibilidade: instalação e execução por uv conforme README. | `uv sync` e comandos oficiais. |
| RNF-011 | Integridade: pastas protegidas permanecem idênticas. | Comparação no passo 12. |
| RNF-012 | Compatibilidade: Python 3.12+, ADK série 2 com versão exata fixada e Gemini. | `pyproject.toml`/lock. |
| RNF-013 | Segurança de decisão: modelo não pode alterar a política. | Inspeção de código e verificador. |
| RNF-014 | Isolamento: desligamento de uma pessoa não toca outra. | Estado da Priscila no cenário 9. |
| RNF-015 | Retomabilidade: resposta humana processada no mesmo pedido após pausa. | Cenário 7. |
| RNF-016 | Observabilidade: chamadas externas expõem início, fim, status e efeito suficientes para comprovar garantias. | Registro administrativo e trilha. |

Não foram adicionadas metas de latência, throughput, SLA ou disponibilidade: o enunciado apenas exige paralelismo observável e tratamento dos modos de falha simulados.

