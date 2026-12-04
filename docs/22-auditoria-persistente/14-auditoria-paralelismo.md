# Auditoria do paralelismo

O plugin observa eventos do Runner sem serializar ramos. A sequência SQLite é
apenas ordem de persistência, não causalidade. Intervalos reais de operações
continuam nos resultados persistidos e nos registros dos adaptadores.
