# Gerenciamento de estados

PedidoStateManager lê o pedido, executa a máquina de estados do domínio e grava payload, estado e versão dentro de uma transação curta. Transições inválidas continuam sendo rejeitadas pelo domínio.

Estados terminais não são reabertos. Atualizações de ramos devem persistir suas próprias operações/resultados; o agregado não deve ser sobrescrito por snapshots concorrentes desnecessários.

O estado de execução ADK e o estado de negócio têm fontes de verdade diferentes.
