# Rastreabilidade e decisões

| Requisito | Componente | Evidência | Status |
|---|---|---|---|
| G1 política decide | PolicyLoader + PolicyEngine | cinco perfis | implementado |
| e-mail oficial | EmailCorporativo | nomes acentuados | validado |
| composição exata | PolicyEngine | matriz oficial | validado |
| deduplicação | identidade canônica | plano sem repetição | validado |
| sensibilidade | classificação do bloco sensiveis | plataforma 8/2 | validado |
| persistência | PlanoSqliteRepository | contrato do Passo 7 | compatível |
| desligamento | catálogo lógico | 19 recursos | preparado |

ADR-004 permanece válido: política em arquivo e cálculo em código, sem autoridade do agente. A aprovação, integração MCP e provisionamento continuam futuros.
