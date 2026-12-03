# Recuperação após reinício

O procedimento é: inicializar o mesmo caminho, consultar pedido por ID, recuperar pendência ativa, recuperar plano/operações/auditoria, obter associação pedido–sessão e criar nova instância do SqliteSessionService para consultar a sessão ADK.

A evidência executada recuperou pedido estruturado, sessão ADK com state marker, pendência consumida, plano, operação, resultado e evento de auditoria. O workflow definitivo e a API ainda não existem; não se declara cenário oficial ponta a ponta homologado.
