# 11. Motor de políticas

O motor é código puro, sem LLM e sem import de `nimbus`. Recebe política carregada de `dados/politica.json`, time e nível canônicos; retorna e-mail booleano, listas de GitHub/canais/papéis deduplicadas e classificação sensível.

Algoritmo: unir `todos`, `por_time[time]`, `por_nivel[nivel]`; remover duplicatas preservando ordem; mapear sensíveis por `(sistema,recurso)`; validar que nenhum recurso criado esteja fora do plano. O cargo não altera acesso, mas permanece requisito de diretório.

O plano é imutável após validação. O agente nunca recebe autoridade para preenchê-lo. Mudança de política durante um pedido deve ser tratada como decisão de consistência futura; a proposta é salvar snapshot/hash da política no plano.

