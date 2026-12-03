# Validação da persistência

Script: experimentos/persistencia/validar_persistencia.py.

Resultado observado: VALIDADO. Foram executados cenários de inicialização repetida, criação/recuperação de pedido, preservação de interpretação e validação, consumo concorrente, plano, operação, resultado, auditoria, associação pedido–sessão e recuperação real de sessão ADK por nova instância.

Saída sanitizada:

    {"status":"VALIDADO","atomic_pending_consumption":[true,false],"request_recovered":true,"session_recovered":true,"audit_recovered":true}

Quantidade: 24 planejados no brief; 10 verificações automatizadas agrupadas executadas; nenhum cenário falhou; cenários de workflow/API definitivos ainda não executados por estarem fora do escopo.
