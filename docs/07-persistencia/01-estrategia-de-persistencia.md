# Estratégia de persistência

SQLite foi mantido conforme ADR-003 e POC-11/12. A biblioteca sqlite3 é da stdlib, transacional, reproduzível com uv e não exige infraestrutura adicional.

O banco da aplicação usa arquivo configurável, foreign keys, WAL e busy timeout. O ADK usa SqliteSessionService com o mesmo arquivo, mas suas tabelas são gerenciadas pelo próprio ADK. O estado efetivo de acessos continua sendo responsabilidade dos sistemas Nimbus.

Trade-off: simplicidade e retomada local contra limites de concorrência e ausência de atomicidade entre aplicação e ADK.
