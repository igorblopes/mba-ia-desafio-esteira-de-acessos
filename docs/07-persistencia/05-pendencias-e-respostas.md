# Pendências e respostas

Pendências de dado faltante e aprovação são armazenadas como JSON discriminado, com estado, pedido, timestamps e referência de interrupção preservados. O índice parcial garante no máximo uma pendência aguardando resposta por pedido.

consumir_atomica executa em BEGIN IMMEDIATE: valida associação, insere a resposta com pendencia_id único e muda a pendência para consumida. Se já consumida, retorna False; resposta de outro pedido ou pendência retorna False.

A aceitação fica persistida antes da retomada do workflow. A resposta não é descartada; uma etapa futura poderá localizar o registro para iniciar/repetir a retomada.
