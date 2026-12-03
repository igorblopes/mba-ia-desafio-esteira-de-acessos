# 7. Workflow de desligamento

1. Extrair pessoa e consultar `consultar_colaborador` pelo MCP.
2. Usar e-mail canônico retornado, nunca nome construído de forma incerta.
3. Derivar universo de times/canais/papéis da política completa, não do perfil atual.
4. Consultar estado de cada sistema por e-mail/recurso.
5. Criar operações de remoção somente para recursos encontrados ou necessários.
6. Remover e-mail, associações GitHub, registros de chat e atribuições cloud por id, idealmente em paralelo por sistema.
7. Em 503, retry; em 504/timeout, consultar novamente antes de repetir.
8. Tratar 404 como já ausente somente após escopo e auditoria.
9. Verificar consolidado sem acessos, incluindo sensíveis, e finalizar.

Cada operação carrega e-mail alvo; nunca há DELETE global. O universo amplo evita sobra de acesso sensível ou legado. Paralelismo é permitido, mas não é critério obrigatório de avaliação do desligamento.

