# Rastreabilidade e riscos

| Requisito | Componente | Mecanismo | Evidência | Status |
|---|---|---|---|---|
| durabilidade | Database e repositórios | arquivo SQLite | script P7 | implementado |
| sessão após reinício | SqliteSessionService | banco nativo ADK | script P7 | validado isoladamente |
| consumo único | PendenciaSqliteRepository | transação + UNIQUE | concorrência P7 | validado |
| decisão humana | DecisaoSqliteRepository | FK e payload | contrato | implementado |
| idempotência | OperacaoSqliteRepository | chave UNIQUE estável | contrato | persistido |
| auditoria | AuditoriaSqliteRepository | sequência + índice | script P7 | validado |

Riscos residuais: retomada API–ADK sem transação distribuída, política e workflows ainda inexistentes, efeitos externos não reconciliados, e empacotamento do layout src a configurar quando a aplicação executável for introduzida.
