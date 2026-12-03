# 23. Riscos arquiteturais

| Risco | Prob./impacto | Prevenção/mitigação | Evidência/passo |
|---|---|---|---|
| ADK não suporta pausa/join esperado | média/alta | POC e fallback API-orquestrador | POC-05–09, Passo 5 |
| schema inválido | média/alta | validação, perguntas, sem efeitos | POC-01 |
| restart perde sessão | média/alta | SQLite de negócio, recuperação | POC-07 |
| modelo altera intenção | baixa/alta | agente sem escrita e política fora do LLM | inspeção/POC-01 |
| cloud duplica após 504 | alta/alta | consulta por e-mail/papel e lock | cenário 8/Passo 7 |
| timeout tratado como ausência | média/alta | estado `unknown`, reconciliação | adapters/Passo 7 |
| ramos serializados | média/alta | gather e timestamps | cenário 2 |
| pendência consumida duas vezes | média/alta | update condicional/transação | cenário 7 |
| trilha perdida | média/alta | SQLite append-only fora do ADK | cenário 11 |
| revogação parcial | média/alta | universo da política + confirmação | cenários 9/10 |
| complexidade excessiva | média/média | monólito, uma agente, SQLite | revisão arquitetural |

Riscos eliminados pelo desenho: modelo com autorização de acesso e importação de `nimbus` são proibidos por dependência. Riscos restantes exigem implementação/POC.

