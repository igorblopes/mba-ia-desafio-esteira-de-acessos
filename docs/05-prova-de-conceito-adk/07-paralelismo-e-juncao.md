# 07 — Paralelismo e junção

O ADK 2.2.0 não exporta `ParallelNode`/`SequentialNode` neste recorte; o fan-out é modelado por edges para uma tupla de nós e o fan-in por `JoinNode`. Quatro ramos independentes foram executados e unidos em um dicionário.

O POC confirmou sobreposição temporal dos ramos e agregação posterior. Falha de um ramo deve permanecer explícita; o join não pode transformar ausência de evidência em sucesso.

