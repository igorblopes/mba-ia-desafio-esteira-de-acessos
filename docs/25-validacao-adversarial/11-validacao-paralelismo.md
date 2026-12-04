# Paralelismo

Foi executada uma prova complementar real contra o simulador: e-mail, GitHub, chat e nuvem foram chamados com `asyncio.gather` e latência adicional. Os quatro registros iniciaram entre `11:40:15.899` e `11:40:15.900` e terminaram em `11:40:16.844`, demonstrando uma janela comum.

Essa prova mede adaptadores concorrentes, não a execução do grafo principal pela API; a comprovação oficial de Carla permanece pendente.
