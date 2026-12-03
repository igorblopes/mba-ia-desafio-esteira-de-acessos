# 2. Regras de negócio

| ID | Regra, origem, pré-condição e comportamento | Exceções | Validação |
|---|---|---|---|
| RN-001 | Pedido chega em texto livre e deve ser interpretado como admissão ou desligamento. Origem: Requisitos 1. | Texto insuficiente gera pergunta. | Pedido estruturado na trilha. |
| RN-002 | Admissão requer pessoa, time, cargo e nível válidos no diretório. | Faltante/inexistente gera pendência, sem escrita. | Cenários 3–4. |
| RN-003 | Desligamento requer pessoa existente e deve ser confirmado no diretório. | Dados inválidos param o fluxo. | Cenários 9–10. |
| RN-004 | E-mail é primeiro nome + último sobrenome, minúsculos, sem acentos, separados por ponto, `@nimbus.dev`. | Nomes compostos seguem primeiro/último. | Estado/verificador. |
| RN-005 | Admissão calcula acessos somando `todos`, bloco do time em `por_time` e bloco do nível em `por_nivel` da política. | Nenhuma escolha do modelo. | Cenários 2, 4, 7, 8. |
| RN-006 | Acessos sensíveis são os marcados no bloco `sensiveis` da política. | Nenhuma inferência livre. | Cenários 5–7. |
| RN-007 | Cada acesso sensível só pode ser criado após aprovação do gestor do time. | Recusa exclui o acesso. | Cenários 5–6. |
| RN-008 | Pendência sensível identifica o gestor responsável e os acessos em questão. | Sem gestor válido, não aprovar silenciosamente. | Cenário 5. |
| RN-009 | Acessos não sensíveis são provisionados enquanto a aprovação aguarda. | Falha transitória ainda exige conclusão correta. | Cenário 5. |
| RN-010 | Recusa do gestor conclui o pedido sem sensíveis e não é falha. | Resposta duplicada é rejeitada. | Cenários 6–7. |
| RN-011 | Resposta humana consome uma única pendência por `pendencia_id`. | Repetição recebe 409 e não altera estado. | Cenário 7. |
| RN-012 | Pedido aguardando resposta sobrevive ao reinício da API. | Reinício no meio da criação está fora de escopo. | Cenário 7. |
| RN-013 | Cada acesso de admissão deve existir exatamente uma vez ao final, salvo sensível recusado. | Falha após gravação exige reconciliação. | Cenário 8 e registro. |
| RN-014 | Chat usa chave de idempotência; nuvem exige consulta/reconciliação antes de repetir. | Nunca criar e compensar duplicidade. | Cenário 8. |
| RN-015 | Sistemas diferentes da admissão são atendidos em paralelo; pedido conclui após os ramos necessários. | Ordem dos quatro sistemas não é requisito. | Cenário 2 e sobreposição temporal. |
| RN-016 | Desligamento revoga todos os acessos da pessoa nos quatro sistemas, inclusive sensíveis. | Falha transitória exige insistência. | Cenários 9–10. |
| RN-017 | Desligamento não afeta acessos de outras pessoas. | Nenhuma remoção global. | Cenário 9. |
| RN-018 | Toda mudança, consulta relevante, pergunta e resposta deve ser explicável na trilha persistida. | Texto de mensagens é livre salvo pontos do fluxo. | Cenário 11. |

## Origem e interpretação

As regras acima são paráfrases rastreáveis das seções “Regras de negócio”, “Requisitos”, “Garantias”, “Trilha” e “Fluxo do avaliador” do enunciado. Estratégias como backoff, locks, banco específico ou formato interno de chave não são regras de negócio; permanecem decisões técnicas.

