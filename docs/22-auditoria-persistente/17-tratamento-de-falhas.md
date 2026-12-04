# Tratamento de falhas

Os pontos de observação usam fail-open para não alterar nem repetir efeitos de
negócio quando a auditoria falha. A persistência explícita de uma operação
continua sob responsabilidade do domínio; uma falha de auditoria não autoriza
marcar o efeito como confirmado.
